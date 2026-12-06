"""Final targeted checks: V2 resolution, real PEE authorized bundle, vertical transition, tactical visibility.
All browser interaction here is Chromium, not a ChatGPT client test.
"""
from pathlib import Path
import json,subprocess,tempfile,copy,math,time,sys
from playwright.sync_api import sync_playwright
import test_live as L
from test_tactical_real import vertical_scene,commit,pv
from pee_bridge import convert,exchange
P=Path(__file__).parent
STATE=P/'reference/modules/graphics3d/src/state.js'
if not STATE.exists():STATE=P.parent/'src/state.js'

def instrument(src):
 return src.replace('ready=true;if(INITIAL_VIEW)',"globalThis.qa={hostUpdate,validateAssetBundle,stature,heightFactor,modelName,models,ids,hit,state:()=>({view:store?.view,cam:{...cam},items,cells,walls,activeFloor,construction:construction?.phase??null,motion:movement,doorMotion:[...doorMotion],tactical,sceneScale}),canonDoor};ready=true;if(INITIAL_VIEW)")
def compile_assets(view):
 return json.loads(subprocess.run(['node',str(P/'scene_assets.cjs')],input=json.dumps(view),capture_output=True,check=True,text=True).stdout)
def same(page,v):assert L.key(page.evaluate('qa.state().view'))==L.key(v)
def start(browser,src,width=1280):
 page=browser.new_page(viewport={'width':width,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(src);page.wait_for_function('!!window.qa && document.getElementById("hint").textContent.startsWith("Clicca")',timeout=10000);page.wait_for_timeout(650);return page,errors
def actual_panel(v,meta,td):
 src=L.bundle(v,meta,td).replace('globalThis.liveTest=', 'globalThis.qa=')
 # L.bundle instruments the same internal scope; append functions needed for asset tests.
 return src.replace('globalThis.qa={applyDelta,showFloor,','globalThis.qa={hostUpdate,validateAssetBundle,applyDelta,showFloor,')

def check_pixels(page,ids):
 return page.evaluate('''ids=>ids.map(id=>{let n=qa.hit.findIndex(q=>q.id===id)+1;return {id,pixels:qa.ids.reduce((s,x)=>s+(x===n),0)}})''',ids)

results={}
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page,errors=start(browser,instrument((P/'appblock.html').read_text()));assert not page.evaluate('!!qa.models.v2high');sizes=[]
 for m in ['v2','legacy','v2high']:
  page.click('#'+m);page.wait_for_function(f'document.getElementById("{m}").getAttribute("aria-pressed")==="true"');page.wait_for_timeout(100)
  s=page.evaluate('''()=>qa.state().items.filter(q=>['hero','goblin'].includes(q.type)).map(q=>{let name=qa.modelName(q),m=qa.models[name];return {type:q.type,mesh:name,triangles:m.f.length,height:(m.bounds[1]-m.bounds[0])*qa.heightFactor(name,q)*qa.state().sceneScale}})''');assert abs(s[0]['height']-1.75)<1e-8 and abs(s[1]['height']-1.05)<1e-8,s;sizes.append(s)
 assert sizes[-1][0]['triangles']==4508;assert not errors;results['lod']={'lazy_high':True,'models':sizes,'errors':errors};page.close()
 # Real PEE snapshots and authentic delta assets, including a rejected wrong revision.
 a,b,c,e,d,d2,d3,meta,gid=L.data()
 with tempfile.TemporaryDirectory() as td:
  page,errors=start(browser,actual_panel(a,meta,td));same(page,a)
  b_assets=compile_assets(b);bad=copy.deepcopy(b_assets);bad['revision']='wrong';r=page.evaluate('''async ([d,m,b])=>{try{await qa.hostUpdate(d,m,b);return false}catch{return true}}''',[d,meta,bad]);assert r;same(page,a)
  assert page.evaluate('''async ([d,m,b])=>await qa.hostUpdate(d,m,b)''',[d,meta,b_assets]);page.wait_for_timeout(600);same(page,b)
  c_assets=compile_assets(c);assert page.evaluate('''async ([d,m,b])=>await qa.hostUpdate(d,m,b)''',[d2,meta,c_assets]);page.wait_for_timeout(600);same(page,c)
  e_assets=compile_assets(e);assert page.evaluate('''async ([d,m,b])=>await qa.hostUpdate(d,m,b)''',[d3,meta,e_assets]);page.wait_for_timeout(600);same(page,e)
  assert not page.evaluate('''async ([d,m,b])=>await qa.hostUpdate(d,m,b)''',[d3,meta,e_assets]);same(page,e);assert not errors
  results['assets']={'valid_revisions':3,'bad_revision_rejected':True,'replay_no_change':True,'assets_by_revision':[{'count':len(z['meshes']),'triangles':z['triangles'],'bytes':z['bytes'],'warnings':z['warnings']} for z in [b_assets,c_assets,e_assets]],'errors':errors};page.close()
 # Real vertical transitions: PEE flight authorization and rejection tested by upstream. Renderer follows only the authorized actor.
 s=vertical_scene();raw=pv(s);v0=convert(raw,'vertical-qa');commit(s,'up','move',id='PRIVATE_HERO',to=[0,0,1],height_m=3,mode='fly');commit(s,'observe-up','combat_observe',id='PRIVATE_HERO');raw1=pv(s);v1=convert(raw1,'vertical-qa');d1=exchange(raw,raw1,'vertical-qa','flight-up');commit(s,'down','move',id='PRIVATE_HERO',to=[0,0,0],height_m=0,mode='fly');commit(s,'observe-down','combat_observe',id='PRIVATE_HERO');raw2=pv(s);v2=convert(raw2,'vertical-qa');d2=exchange(raw1,raw2,'vertical-qa','flight-down')
 with tempfile.TemporaryDirectory() as td:
  page,errors=start(browser,actual_panel(v0,{},td));same(page,v0);assert page.evaluate('qa.state().activeFloor')==0
  for d,v,expected in [(d1,v1,1),(d2,v2,0)]:
   assert page.evaluate('''async ([d,b])=>await qa.hostUpdate(d,{},b)''',[d,compile_assets(v)]);page.wait_for_timeout(600);same(page,v);assert page.evaluate('qa.state().activeFloor')==expected
   if expected==1:assert page.evaluate("qa.state().cells.find(c=>c.at.join()==='0,0,1').surface") is False
  assert not errors;results['vertical']={'real_pee_flight_up_and_return':True,'air_cell_no_solid_floor':True,'follow_authorized_floor':True,'errors':errors};page.close()
 # Synthetic narrow corridor with authorized known cells/actors/walls only. No secret scenario data.
 corridor={'schema':1,'scene':'corridor-qa','revision':'corridor-0','scale':1.5,'basis':'Fixture sintetica, non partita reale.','cells':[{'at':[x,0,0],'z':0,'label':'Corridoio','memory':False} for x in range(10)],'entities':[],'edges':[]}
 for x in range(10):
  for side in ['N','S']:corridor['edges'].append({'id':f'w{x}-{side}','at':[x,0,0],'dir':side,'memory':False,'state':'wall','bottom_m':0,'top_m':2.8})
 for id,x,typ,owned in [('hero',1,'humanoid',True),('enemy-1',4,'goblin',False),('enemy-2',7,'goblin',False)]:corridor['entities'].append({'id':id,'type':typ,'at':[x,0,0],'label':id,'description':'Creatura osservata.','memory':False,'owned':owned,'facing':0,'offset':[0,0],'state':'','variant':{'species':'human','pose':'standing'} if owned else {}})
 with tempfile.TemporaryDirectory() as td:
  page,errors=start(browser,actual_panel(corridor,{'combatants':['hero','enemy-1','enemy-2']},td),390);page.click('#tactical');page.wait_for_timeout(120);counts=[];start_time=time.monotonic()
  for a in range(0,360,15):
   page.locator('#angle').evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input"))}',a);page.wait_for_timeout(65);pix=check_pixels(page,['hero','enemy-1','enemy-2']);assert all(n['pixels']>=8 for n in pix),(a,pix);counts.extend(n['pixels'] for n in pix)
  elapsed=time.monotonic()-start_time
  # A known new cell/wall is composed; existing scene state remains unchanged by skipping.
  v=copy.deepcopy(corridor);v['revision']='corridor-1';v['cells'].append({'at':[10,0,0],'z':0,'label':'Corridoio','memory':False});v['edges'].append({'id':'w10-N','at':[10,0,0],'dir':'N','memory':False,'state':'wall','bottom_m':0,'top_m':2.8});d=json.loads(subprocess.run(['node','-e','const S=require(process.argv[1]);let [a,b]=JSON.parse(require("fs").readFileSync(0,"utf8"));process.stdout.write(JSON.stringify(S.delta(a,b,"grow")))',str(STATE.resolve())],input=json.dumps([corridor,v]),text=True,check=True,capture_output=True).stdout)
  assert page.evaluate('''async ([d,b])=>await qa.hostUpdate(d,{},b)''',[d,compile_assets(v)]);assert page.evaluate('qa.state().construction!==null');page.click('#skipBuild');assert page.evaluate('qa.state().construction===null');same(page,v);assert not errors
  results['corridor']={'camera_samples':24,'actor_samples':72,'min_actor_pixels':min(counts),'new_cell_and_wall':True,'skip_preserves_state':True,'duration_seconds_including_waits':round(elapsed,2),'errors':errors};page.close()
 browser.close()
(P/'final-results.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
