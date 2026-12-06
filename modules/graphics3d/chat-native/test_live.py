"""PEE real -> player-safe view -> inline renderer -> proposal -> trusted Master -> real delta.
No claim of a native ChatGPT host or persistent across-turn test. Instrumentation is test-only.
"""
from pathlib import Path
import sys,json,subprocess,tempfile,time,copy,math
from playwright.sync_api import sync_playwright
P=Path(__file__).parent
REF=P/'reference/modules'
if not REF.exists():REF=P.parent.parent
sys.path[:0]=[str(REF/'graphics3d'),str(REF/'pee_v04d'),str(REF/'graphics3d/tests')]
from pee import SceneCombat,CombatSession
from pee_bridge import export_authorized,convert,exchange,digest
from test_tactical_real import scene,commit,pv,vertical_scene

def data():
 s=scene();commit(s,'add-visible-goblin','actor_set',id='PRIVATE_GOBLIN',at=[1,1,0],height_m=0,label='Goblin');commit(s,'obs-goblin','combat_observe',id='PRIVATE_HERO')
 raw=pv(s);known_goblin='known-'+digest('Goblin');assert any(a['label']=='Goblin' for a in raw['actors'])
 def door_overlay(state):return dict(id='known-door',type='door_wood',at=[1,1,0],label='Porta di legno',description='Porta nota.',memory=False,owned=False,facing=90,offset=[.5,0],state=state,variant={})
 appearances={'hero':dict(type='humanoid',facing=0,variant={'species':'human','role':'rogue','armor':'leather','hand':'dagger','pose':'standing','hair':'short'}),known_goblin:dict(type='goblin',variant={})}
 a=export_authorized(s,'PRIVATE_HERO','live-qa',master=True,narrative_entities=[door_overlay('closed')],actor_appearances=appearances)
 meta={'heights_m':{'hero':1.76,known_goblin:1.04},'doors':{'known-door':{'hinge':1,'swing':-1,'open_angle':90,'ajar_angle':45}},'combatants':['hero',known_goblin]}
 # PEE step, authorized by the Master; no local scene mutation by selecting a destination.
 commit(s,'move-qa','move',id='PRIVATE_HERO',to=[1,0,0],height_m=0);commit(s,'observe-step','combat_observe',id='PRIVATE_HERO');raw2=pv(s)
 b=convert(raw2,'live-qa',narrative_entities=[door_overlay('closed')],actor_appearances=appearances)
 d=exchange(raw,raw2,'live-qa','step-qa',previous_entities=[door_overlay('closed')],current_entities=[door_overlay('closed')],previous_appearances=appearances,current_appearances=appearances,animate_step=True)
 # Open known barrier (Master authorizes the operation). Bridge observes it; overlay is separately authorized.
 commit(s,'open-qa','wall_state',id='PRIVATE_DOOR',open=True);commit(s,'observe-open','combat_observe',id='PRIVATE_HERO');raw3=pv(s)
 c=convert(raw3,'live-qa',narrative_entities=[door_overlay('open')],actor_appearances=appearances)
 d2=exchange(raw2,raw3,'live-qa','open-qa',previous_entities=[door_overlay('closed')],current_entities=[door_overlay('open')],previous_appearances=appearances,current_appearances=appearances)
 # Share already observed upper floor, not hidden/unobserved geometry.
 commit(s,'share-qa','share',**{'from':'PRIVATE_ALLY','to':'PRIVATE_HERO'});raw4=pv(s)
 e=convert(raw4,'live-qa',narrative_entities=[door_overlay('open')],actor_appearances=appearances)
 d3=exchange(raw3,raw4,'live-qa','share-qa',previous_entities=[door_overlay('open')],current_entities=[door_overlay('open')],previous_appearances=appearances,current_appearances=appearances)
 for v in [a,b,c,e,d,d2,d3]:assert 'PRIVATE_' not in json.dumps(v) and 'SEGRETA' not in json.dumps(v) and 'Nemico segreto' not in json.dumps(v)
 return a,b,c,e,d,d2,d3,meta,known_goblin

def bundle(view,meta,td):
 pp=Path(td);(pp/'view.json').write_text(json.dumps(view));(pp/'meta.json').write_text(json.dumps(meta));subprocess.run([sys.executable,str(P/'build.py'),'--view',str(pp/'view.json'),'--visual-meta',str(pp/'meta.json'),'--out',str(pp/'panel.html')],check=True,capture_output=True,text=True)
 src=(pp/'panel.html').read_text();assert 'PRIVATE_' not in src and 'CAMERA SEGRETA QA' not in src
 src=src.replace('ready=true;if(INITIAL_VIEW)',"globalThis.liveTest={applyDelta,showFloor,stature,heightFactor,modelName,models,ids,hit,state:()=>({view:store?.view,cam:{...cam},items,cells,walls,activeFloor,construction:construction?.phase??null,motion:movement,doorMotion:[...doorMotion],tactical,sceneScale}),canonDoor};ready=true;if(INITIAL_VIEW)")
 return '<meta name="viewport" content="width=device-width,initial-scale=1"><script>window.__bindings={setIntent:x=>window.lastIntent=x};window.__effect=f=>window.hostEffect=f;</script><div style="max-width:760px;margin:auto">'+src+'</div>'

def key(v):
 return {**v,'cells':sorted(v['cells'],key=lambda x:x['at']),'entities':sorted(v['entities'],key=lambda x:x['id']),'edges':sorted(v['edges'],key=lambda x:x['id'])}

def state(page):return page.evaluate('liveTest.state()')
def same(page,v):assert key(state(page)['view'])==key(v)
def wait(page):page.wait_for_timeout(650)
def send(page,d):return page.evaluate('(d)=>{window.__bindings.authorizedDelta=d;window.hostEffect();return document.getElementById("hint").textContent}',d)

def test_main(p,a,b,c,e,d,d2,d3,meta,gid,td):
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);results=[];src=bundle(a,meta,td)
 for width in [1280,390]:
  page=browser.new_page(viewport={'width':width,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(src);page.wait_for_function('!!window.liveTest && typeof window.hostEffect === "function"', timeout=10000);wait(page);same(page,a)
  assert page.locator('#doorlab').is_hidden();assert page.locator('#v2').is_hidden();assert page.locator('#floor').is_hidden() or page.locator('#floors').is_hidden()
  st=state(page);assert len(st['items'])>=3 and st['activeFloor']==0
  assert any(q['doorSupported'] and q['doorQuarter']==1 for q in st['items'] if q['id']=='known-door')
  # Height ratio and real model (not fallback marker), scaled in metres independently of occupied tactical cells.
  sizes=page.evaluate('''()=>liveTest.state().items.filter(q=>['hero','goblin'].includes(q.type)).map(q=>{let k=liveTest.modelName(q),m=liveTest.models[k],h=(m.bounds[1]-m.bounds[0])*liveTest.heightFactor(k,q)*liveTest.state().sceneScale;return {id:q.id,key:k,physical:liveTest.stature(q),actualBounding:h,triangles:m.f.length}})''')
  assert len(sizes)==2 and all(q['key'].startswith('p-') for q in sizes),sizes
  H=next(q for q in sizes if q['id']=='hero');G=next(q for q in sizes if q['id']==gid);assert H['physical']==1.76 and G['physical']==1.04 and H['actualBounding']>G['actualBounding']*1.35,sizes
  page.click('#tactical');page.wait_for_timeout(150)
  # Actual depth-buffer picking of the two actors in the top-down tactical view.
  for id in ['hero',gid]:
   uv=page.evaluate('''id=>{let i=liveTest.hit.findIndex(q=>q.id===id)+1;let buf=liveTest.ids;let p=buf.findIndex(n=>n===i);return p<0?null:[p%680,Math.floor(p/680)]}''',id);assert uv,(width,id)
   rect=page.locator('#map').bounding_box();page.mouse.click(rect['x']+(uv[0]+.5)*rect['width']/680,rect['y']+(uv[1]+.5)*rect['height']/450);page.locator('#popup').wait_for(state='visible');assert page.locator('#popup strong').inner_text()==next(q['label'] for q in a['entities'] if q['id']==id);page.locator('#popup').get_by_role('button',name='Chiudi dettagli').click()
  # Proposal only, not a local move. Find the authorized destination on canvas.
  uv=page.evaluate('''()=>{let i=liveTest.hit.findIndex(q=>q.type==='cell'&&q.at.join()==='1,0,0')+1;let p=liveTest.ids.findIndex(n=>n===i);return p<0?null:[p%680,Math.floor(p/680)]}''');assert uv
  rect=page.locator('#map').bounding_box();page.mouse.click(rect['x']+(uv[0]+.5)*rect['width']/680,rect['y']+(uv[1]+.5)*rect['height']/450);page.locator('#popup').get_by_role('button',name='Proponi spostamento').click();intent=page.evaluate('lastIntent.intent');assert intent['kind']=='move' and intent['target']==[1,0,0] and intent['revision']==a['revision'];same(page,a)
  beforeCam=state(page)['cam'];send(page,d);wait(page);same(page,b);assert state(page)['cam']==beforeCam
  send(page,d);wait(page);same(page,b) # replay: no mutation
  bad=copy.deepcopy(d);bad['event']='stale-test';send(page,bad);assert 'rifiutato' in page.locator('#hint').inner_text();same(page,b)
  # PEE-authorized opening. In the actual panel, no door lab can mutate the state.
  send(page,d2);wait(page);same(page,c);assert page.evaluate("liveTest.canonDoor(liveTest.state().items.find(q=>q.id==='known-door'))") == 90
  send(page,d3);wait(page);same(page,e);assert page.locator('#floors').is_visible();before=page.evaluate('lastIntent');page.select_option('#floor','1');wait(page);assert state(page)['activeFloor']==1;assert not any(q['id']=='hero' for q in state(page)['items']);same(page,e);assert page.evaluate('lastIntent')==before
  # Cannot propose walking on another floor from a display-only floor selection.
  other=page.evaluate('''()=>{let q=liveTest.state().cells[0],i=liveTest.hit.indexOf(q)+1;return liveTest.ids.findIndex(n=>n===i)}''') # object copies in browser? state returns same in JS, valid
  if other>=0:
   rect=page.locator('#map').bounding_box();page.mouse.click(rect['x']+(other%680+.5)*rect['width']/680,rect['y']+(other//680+.5)*rect['height']/450);assert page.locator('#popup').get_by_role('button',name='Proponi spostamento').count()==0
  page.select_option('#floor','0');wait(page);same(page,e);assert not errors,errors
  results.append({'width':width,'sizes':sizes,'real_pee_projection':True,'proposal_no_mutation':True,'authorized_step':True,'authorized_door_open':True,'delta_replay_and_stale':True,'player_safe':True,'known_floor_selection':True,'tactical_picking':True,'errors':errors});page.close()
 browser.close();return results

if __name__=='__main__':
 a,b,c,e,d,d2,d3,meta,gid=data()
 with tempfile.TemporaryDirectory() as td, sync_playwright() as p:result=test_main(p,a,b,c,e,d,d2,d3,meta,gid,td)
 print(json.dumps(result,indent=2));(P/'live-results.json').write_text(json.dumps(result,indent=2))
