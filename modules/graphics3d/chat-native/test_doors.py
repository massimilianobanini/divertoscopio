from pathlib import Path
from playwright.sync_api import sync_playwright
import json, math, hashlib
P=Path(__file__).parent
src=(P/'appblock.html').read_text()
# Instrumented geometry access only in test; not exposed in player build.
src=src.replace('ready=true;if(INITIAL_VIEW)', 'globalThis.doorTest={doorPivot,doorPoint,vertices:models.door.v,frame:frameMesh.v,cam:()=>({...cam}),ids,hit,state:()=>({hinge,swing,doorAngle,doorLab,scene,revision})};ready=true;if(INITIAL_VIEW)')
res=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for width in [1280,390]:
  page=b.new_page(viewport={'width':width,'height':1000});errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div style="max-width:760px;margin:auto">'+src+'</div>');page.wait_for_function("window.doorTest&&document.getElementById('hint').textContent.startsWith('Clicca')");page.evaluate('window.__bindings={setIntent:x=>window.lastIntent=x}');canvas=page.locator('#map')
  def wait():page.wait_for_timeout(90)
  def shot():return canvas.evaluate('(c)=>c.toDataURL()')
  before=shot();camera=page.evaluate('doorTest.cam()');page.click('#doorlab');wait();assert page.locator('#doorcontrols').is_visible();assert page.evaluate('doorTest.state().doorLab');page.locator('#rv').screenshot(path=str(P/f'door-closed-{width}.png'))
  checks=page.evaluate('''()=>{let T=doorTest,maxError=0,maxRigidityError=0,minClearance=Infinity,n=0;for(let h of [-1,1])for(let d of [-1,1])for(let a=0;a<=90;a+=.5){let [x,y]=T.doorPivot(h,d),p=T.doorPoint([x,y,.6],h,d,a);maxError=Math.max(maxError,Math.hypot(p[0]-x,p[1]-y,p[2]-.6));let v=T.vertices.map(v=>T.doorPoint(v,h,d,a));for(let i=0;i<v.length;i++){let q=T.vertices[i];maxRigidityError=Math.max(maxRigidityError,Math.abs(Math.hypot(v[i][0]-x,v[i][1]-y)-Math.hypot(q[0]-x,q[1]-y)),Math.abs(q[2]-v[i][2]));if(v[i][1]>-.605&&v[i][1]<-.395)minClearance=Math.min(minClearance,.402-Math.abs(v[i][0]));}n++}return {n,maxError,maxRigidityError,minClearance}}''');assert checks['n']==724 and checks['maxError']<1e-12 and checks['maxRigidityError']<1e-12 and checks['minClearance']>=0,checks
  images=set();poses=0
  for h in [-1,1]:
   if h==1:page.click('#hinge')
   for d in [1,-1]:
    if page.evaluate('doorTest.state().swing')!=d:page.click('#swing')
    for key,angle in [('closed',0),('half',45),('opened',90)]:
     page.click('#'+key);wait();assert page.evaluate('doorTest.state().doorAngle')==angle;images.add(shot());poses+=1
  assert len(images)>=8
  # Actual pixel click on transformed leaf (use ID buffer to locate a visible door pixel in right half).
  uv=page.evaluate('''()=>{let id=doorTest.hit.findIndex(x=>x.id==='door')+1;for(let y=175;y<300;y++)for(let x=360;x<500;x++)if(doorTest.ids[y*680+x]===id)return [x,y];return null}''');assert uv
  rect=canvas.bounding_box();page.mouse.click(rect['x']+(uv[0]+.5)*rect['width']/680,rect['y']+(uv[1]+.5)*rect['height']/450);wait();assert page.locator('#popup strong').inner_text()=='Porta di legno';page.locator('#popup').get_by_role('button',name='Chiudi dettagli').click();assert page.evaluate('typeof lastIntent')=='undefined'
  page.click('#closed');wait();page.click('#animateDoor');page.wait_for_function('doorTest.state().doorAngle===90');page.click('#animateDoor');page.wait_for_function('doorTest.state().doorAngle===0');page.click('#animateDoor');page.wait_for_timeout(70);page.click('#half');page.wait_for_timeout(500);assert page.evaluate('doorTest.state().doorAngle')==45
  page.locator('#rv').screenshot(path=str(P/f'door-half-{width}.png'));page.click('#opened');wait();page.locator('#rv').screenshot(path=str(P/f'door-open-{width}.png'));page.click('#doorcontext');wait();assert page.evaluate('doorTest.state().doorAngle')==90 and shot()!=before;page.locator('#rv').screenshot(path=str(P/f'door-context-{width}.png'));page.click('#doorcontext');wait();assert page.evaluate('doorTest.state().doorAngle')==90;page.click('#back');wait();assert shot()==before and page.evaluate('doorTest.cam()')==camera;assert page.evaluate('doorTest.state().doorAngle')==0;assert not page.locator('#doorcontrols').is_visible();assert page.evaluate('typeof lastIntent')=='undefined'
  page.select_option('#objects','door');page.locator('#popup').get_by_role('button',name='Prova ad aprire',exact=True).click();assert page.evaluate('lastIntent.intent.action')=='open' and page.evaluate('doorTest.state().doorAngle')==0
  assert not errors,errors;res.append({'viewport':width,'geometry':checks,'poses':poses,'distinct_views':len(images),'pixel_picking':True,'animation_open_close_interrupt':True,'restore_identical':True,'preview_no_intent':True,'errors':errors});page.close()
 b.close()
print(json.dumps(res,indent=2));(P/'door-test-results.json').write_text(json.dumps(res,indent=2))
