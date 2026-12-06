"""Synthetic public integration smoke test, no campaign data. Run with Python and Playwright."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import json,sys
from master_support import SceneCombat,CombatSession,commit,digest
from controller_fast import Controller
from action_dungeon import ActionDungeon
from clock_restore import load_clock,save_clock
from verified_restore import local_key
from host import prepare,review_intent,authorize_step,authorize_clock
from build import build
from playwright.sync_api import sync_playwright

checks={}
def ck(k,v):
    if not v:raise AssertionError(k)
    checks[k]=True
def same_view(a,b):
    a,b=deepcopy(a),deepcopy(b)
    for v in (a,b):
        v['cells'].sort(key=lambda c:c['at']);v['entities'].sort(key=lambda e:e['id']);v['edges'].sort(key=lambda e:e['id'])
    return a==b
def reject(k,f):
    try:f()
    except (ValueError,RuntimeError):checks[k]=True;return
    raise AssertionError(k)

def fixture():
    s=SceneCombat(size=1.5,unit='m',ambient=True,diagonal='equal')
    def apply(e,op,**kw):s.apply(e,op,authorized=True,**kw)
    for x in range(7):
        for y in range(4):apply(f'cell{x}-{y}','cell_set',at=[x,y,0],height_m=0,label='Sala sintetica')
    apply('hidden-cell','cell_set',at=[7,0,0],height_m=0,label='HIDDEN_TEST_SENTINEL');apply('hidden-mask','conceal_cell',at=[7,0,0]);apply('hidden-wall','wall_set',id='qa-hidden-wall',a=[6,0,0],b=[7,0,0],low_m=0,high_m=3,label='HIDDEN_TEST_WALL')
    apply('pier','volume_set',id='qa-pier',cells=[[1,3,0]],low_m=0,high_m=3,opaque=True,blocks=True)
    apply('door','wall_set',id='qa-door',a=[3,0,0],b=[4,0,0],low_m=0,high_m=3,label='Porta')
    for id,label,at in [('qa-hero','Ada',[1,1,0]),('qa-foe','Avversario',[5,1,0]),('qa-neutral','Viandante',[5,3,0])]:apply(id,'actor_set',id=id,at=at,height_m=0,label=label,body_m=1.75,eye_m=1.6)
    apply('profile','combat_profile',ruleset='dnd2014')
    for id,hostile in [('qa-hero',['qa-foe']),('qa-foe',['qa-hero']),('qa-neutral',[])]:
        apply('facts-'+id,'combat_facts',id=id,reach_m=1.5,hostile_to=hostile,reaction_available=True,sees={j:True for j in hostile});apply('observe-'+id,'combat_observe',id=id)
    apply('light','light_profile_set',id='qa-lamp',at=[2,2,0],height_m=1.2,bright_m=3,dim_m=6)
    apply('hidden-light','light_profile_set',id='qa-hidden-lamp',at=[7,0,0],height_m=1,bright_m=1,dim_m=1)
    c=Controller(CombatSession(s.snapshot(),master=True),{'qa-foe':{'reach':1.5,'hostile':['qa-hero'],'allowance':6,'patrol':[]},'qa-neutral':{'reach':1.5,'hostile':[],'allowance':6,'patrol':[]}},hero_id='qa-hero',scene_id='synthetic-preview')
    w=ActionDungeon(c);w.configure_sound(doors={'qa-door':4});w.configure_coordination();w.configure_actions();return w

def run(folder):
    w=fixture();c=w.controller;s=c.session
    app={'hero':{'type':'humanoid','variant':{'species':'human','role':'rogue','hand':'rapier','armor':'leather'}},'known-'+digest('Avversario'):{'type':'goblin','variant':{}},'known-'+digest('Viandante'):{'type':'guard','variant':{}}}
    materials={f'{x},{y},0':'stone' for x in range(7) for y in range(4)}
    pier={'id':'public-pier','type':'pillar','at':[1,3,0],'label':'Pilastro','description':'Pilastro osservabile','memory':False,'owned':False,'facing':0,'offset':[0,0],'state':'','variant':{}}
    kwargs={'obstacle_grants':{'qa-pier':pier},'actor_appearances':app,'surface_materials':materials,'grants':{'qa-lamp':'light-demo','qa-hidden-lamp':'light-hidden'}}
    a,p0=prepare(w,serial=1,**kwargs)
    ck('no_hidden_geometry',[7,0,0] not in [q['at'] for q in a['view']['cells']]);ck('no_hidden_label','HIDDEN_TEST' not in json.dumps(a['view']));ck('light_grant_filtered',[l['id'] for l in p0['lights']['lights']]==['light-demo']);ck('neutral_not_targeting',c.target_label('qa-neutral') is None)
    ck('pier_observed',a['piers'].get('public-pier',{}).get('dims_m')==[1.5,1.5,3.0]);ck('pier_no_floor',any(q['at']==[1,3,0] and q.get('surface') is False for q in a['view']['cells']))
    html=build(a['view'],p0['meta'],p0['clock'],p0['lights'],piers=p0['piers']);(folder/'initial.html').write_text(html)
    ck('no_master_identifiers',all(k not in html for k in ['qa-hero','qa-foe','qa-hidden-lamp','HIDDEN_TEST_SENTINEL','qa-neutral']))
    move={'scene':a['view']['scene'],'revision':a['view']['revision'],'kind':'move','action':'move','target':[2,1,0],'status':'proposta_non_risolta'}
    reject('unknown_cell',lambda:review_intent(w,a,{**move,'target':[7,0,0]}));reject('pier_not_walkable',lambda:review_intent(w,a,{**move,'target':[1,3,0]}));reject('explicit_master_required',lambda:authorize_step(w,a,move,event_id='walk',noise_profile='normal',receipt='no'))
    r=authorize_step(w,a,move,master=True,event_id='walk',noise_profile='normal',receipt='Master smoke: passo risolto')
    reject('stale_master_revision',lambda:review_intent(w,a,move))
    ck('move_committed',r['status']=='complete');ck('noise_receipt',r['noise']['heard_count']>=1)
    b,p1=prepare(w,serial=2,previous=a,animate_step=True,**kwargs);ck('animation_authorized',p1.get('animation',{}).get('kind')=='walk')
    ck('clock_not_advanced_by_move',p1['clock']['elapsed_ms']==0);ck('delta_valid',p1['delta']['base']==a['view']['revision']);ck('mesh_reuse',len(p1['assets'].get('reuse',[]))>0);ck('mesh_reduction',len(json.dumps(p1['assets']))<len(json.dumps(b['_assets'])))
    w.schedule('private_alarm','alarm',6000,payload={'description':'HIDDEN_TEST_EVENT'},revision=s.revision)
    # Scheduling changed only Master-private state, but refresh the trusted capture revision if needed.
    clock={'scene':b['view']['scene'],'revision':b['view']['revision'],'kind':'clock','action':'advance','status':'proposta_non_risolta','clock_serial':2,'duration_ms':6000}
    reject('wrong_clock_serial',lambda:review_intent(w,b,{**clock,'clock_serial':1}));ck('clock_authorized',authorize_clock(w,b,clock,master=True,receipt='Master smoke: avanza')['accepted'])
    cc,p2=prepare(w,serial=3,previous=b,**kwargs);ck('time_advanced',p2['clock']['elapsed_ms']==6000 and p2['clock']['paused']);ck('private_event_omitted','HIDDEN_TEST_EVENT' not in json.dumps(p2))
    ck('calendar_blocks',w.step()['pending_kind']=='calendar');w.resolve_event('private_alarm','execute','Master smoke: allarme risolto',revision=s.revision)
    r=w.step();ck('npc_step',r['status']=='next_actor' and s.scene.s['actors']['qa-foe']['at']!=[5,1,0]);r=w.step()
    if c.pending:w.resolve('acknowledge','Master smoke: decisione neutrale')
    ck('neutral_no_attack',c.pending is None);ck('cycle_complete',not w.active)
    d,p3=prepare(w,serial=4,previous=cc,**kwargs);ck('npc_delta',p3.get('delta') is not None);ck('clock_resume',not p3['clock']['paused']);
    # Authenticated local cache restoration (not supplied to player).
    key=local_key(folder/'local.key');save_clock(w,folder/'checkpoint.json',folder/'local.cache',key);u,hit=load_clock(folder/'checkpoint.json',folder/'local.cache',key,ActionDungeon);ck('cache_restore',hit and u.controller.hero_id=='qa-hero' and u.controller.scene_id=='synthetic-preview' and u.controller.session.snapshot(master=True)==s.snapshot(master=True));ck('calendar_restored',u.events==w.events and u.elapsed_ms==w.elapsed_ms)
    commit(s,'light-off','light_profile_remove',id='qa-lamp');e,p4=prepare(w,serial=5,previous=d,**kwargs);ck('light_off',not p4['lights']['lights']);ck('master_ids_not_in_packets',all(k not in json.dumps([p1,p2,p3,p4]) for k in ['qa-hero','qa-foe','qa-neutral','qa-hidden-lamp','private_alarm','HIDDEN_TEST']))
    for i,p in enumerate([p0,p1,p2,p3,p4]):(folder/f'packet{i}.json').write_text(json.dumps(p))
    results=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
        for width in (1280,390):
            pg=browser.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce' if width==390 else 'no-preference');errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_default_timeout(5000);print('browser',width,flush=True);pg.evaluate('window.__bindings={setIntent:p=>{window.lastIntent=p}}');pg.set_content(html.replace('ready=true;if(INITIAL_VIEW)', 'globalThis.__qaPick=()=>{cancelBuild();draw();let n=hit.indexOf(cells.find(q=>q.at.join()==="2,1,0"))+1;let i=ids.findIndex((x,j)=>x===n&&ids[j+1]===n&&ids[j+W]===n);let r=document.getElementById("map").getBoundingClientRect();return i<0?null:{x:(i%W+.5)*r.width/W,y:(Math.floor(i/W)+.5)*r.height/H}};ready=true;if(INITIAL_VIEW)'));pg.wait_for_function('!!window.previewRC66D',timeout=20000)
            pg.evaluate('window.initialCanvas=document.getElementById("map")');prefix=str(width)+'-'
            ck(prefix+'initial',pg.evaluate('previewRC66D.view()')==a['view']);ck(prefix+'clock',pg.evaluate('previewRC66D.clock().elapsed_ms')==0)
            print('initial ready',width,flush=True);pg.locator('#tactical').click();pg.wait_for_timeout(200);pg.wait_for_timeout(150)
            pixel=pg.evaluate('window.__qaPick()')
            print('pixel',width,pixel,flush=True);ck(prefix+'target_selectable',pixel is not None);pg.locator('#map').click(position=pixel);pg.locator('#popup').get_by_role('button',name='Proponi spostamento',exact=True).click();ck(prefix+'actual_move_intent',pg.evaluate('lastIntent.intent')==move);ck(prefix+'click_no_mutation',same_view(pg.evaluate('previewRC66D.view()'),a['view']));pg.locator('#tactical').click()
            print('click move pass',width,flush=True);pg.locator('#lc-advance').click();intent=pg.evaluate('lastIntent');ck(prefix+'clock_proposal',intent['intent']['kind']=='clock' and pg.evaluate('previewRC66D.clock().elapsed_ms')==0)
            bad=deepcopy(p1);bad['assets']['reuse'].append('p-'+'0'*24);ck(prefix+'invalid_cache_rejected',pg.evaluate('async p=>{try{await previewRC66D.update(p);return false}catch{return true}}',bad));bad=deepcopy(p1);bad['animation']['event']='bad';ck(prefix+'invalid_clip_rejected',pg.evaluate('async p=>{try{await previewRC66D.update(p);return false}catch{return true}}',bad));ck(prefix+'atomic_clip_rejection',pg.evaluate('previewRC66D.view()')==a['view'])
            for i,(p,v) in enumerate([(p1,b),(p2,cc),(p3,d),(p4,e)],1):
                result=pg.evaluate('p=>previewRC66D.update(p)',p);print(width,i,result,flush=True);actual=pg.evaluate('previewRC66D.view()');
                ck(prefix+'packet-'+str(i),not result['errors'] and same_view(actual,v['view']));pg.wait_for_timeout(450)
                ck(prefix+'clock-'+str(i),pg.evaluate('previewRC66D.clock()')==p['clock'])
            ck(prefix+'duplicate_rejected',pg.evaluate('async p=>{try{await previewRC66D.update(p);return false}catch{return true}}',p4));ck(prefix+'same_canvas',pg.evaluate('window.initialCanvas===document.getElementById("map")'));ck(prefix+'no_errors',not errors);pg.screenshot(path=str(folder/f'final-{width}.png'));pg.close()
        browser.close()
    return checks
if __name__=='__main__':
    if len(sys.argv)>1:
        folder=Path(sys.argv[1]).resolve();folder.mkdir(parents=True,exist_ok=True);run(folder);(folder/'results.json').write_text(json.dumps(checks,indent=2));print('PASS',len(checks))
    else:
        with TemporaryDirectory() as d:run(Path(d));print('PASS',len(checks))
