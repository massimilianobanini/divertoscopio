from pathlib import Path
from playwright.sync_api import sync_playwright
import json, time
P=Path(__file__).parent
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for width in [1280,390]:
  page=browser.new_page(viewport={'width':width,'height':900});errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
  page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div style="max-width:760px;margin:auto">'+(P/'appblock.html').read_text()+'</div>')
  page.wait_for_function("document.getElementById('hint').textContent.startsWith('Clicca')",timeout=15000)
  page.evaluate("window.__bindings={setIntent:x=>window.lastIntent=x}")
  canvas=page.locator('#map');page.locator('#rv').screenshot(path=str(P/f'initial-{width}.png'))
  def shot(): return canvas.evaluate('(c)=>c.toDataURL()')
  def wait(): page.wait_for_timeout(80)
  before=shot(); page.click('#top');wait();assert shot()!=before and page.locator('#tilt').input_value()=='90';page.click('#reset');wait();assert shot()==before
  # compare rotation across samples incl 360 and each visual mode
  start=time.monotonic(); hashes=set()
  for a in range(0,360,30):
   page.locator('#angle').evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input"))}',a);wait();hashes.add(shot())
  assert len(hashes)>=11
  page.click('#reset');wait();assert shot()==before
  page.click('#grid');wait();assert shot()!=before;page.click('#grid');wait();assert shot()==before
  page.click('#cut');wait();assert shot()!=before;page.click('#cut');wait();assert shot()==before
  page.click('#center');wait();assert shot()!=before;page.click('#reset');wait();assert shot()==before
  # actual object selection using known visible pixel: find colors in changed outline after dropdown
  for value,action,expect in [('door','Prova ad aprire','open'),('enemy','Proponi attacco','attack'),('crate','Proponi interazione','interact')]:
   page.select_option('#objects',value);page.locator('#popup').wait_for(state='visible');assert page.locator('#popup').bounding_box()['x']>=canvas.bounding_box()['x']
   page.locator('#popup').get_by_role('button',name=action,exact=True).click();assert page.evaluate('lastIntent.intent.action')==expect;assert page.evaluate('lastIntent.intent.target')==value
   assert page.evaluate('lastIntent.intent.revision')=='demo-0'
  page.click('#reset');wait();page.select_option('#objects','');wait();assert shot()==before
  # select via actual pixel coordinates on the floor, then invoke movement
  page.click('#top');wait();box=canvas.bounding_box();picked=False
  for u,v in [(340,238),(310,210),(370,260),(280,265)]:
   page.mouse.click(box['x']+u/680*box['width'],box['y']+v/450*box['height']);wait()
   if page.locator('#popup').is_visible() and 'Cella' in page.locator('#popup strong').inner_text():picked=True;break
  assert picked
  page.locator('#popup').get_by_role('button',name='Proponi spostamento').click();assert page.evaluate('lastIntent.intent.kind')=='cell';assert len(page.evaluate('lastIntent.intent.target'))==3
  page.click('#reset');page.select_option('#objects','');wait();assert shot()==before
  page.click('#inspect');wait();assert page.locator('#back').is_visible();v2=shot();page.locator('#rv').screenshot(path=str(P/f'inspect-{width}.png'));page.click('#legacy');wait();assert shot()!=v2;page.click('#v2');wait();assert shot()==v2;page.click('#back');wait();assert shot()==before
  # drag camera and pan, zoom wheel
  box=canvas.bounding_box();x=box['x']+box['width']*.45;y=box['y']+box['height']*.45
  page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+55,y+12,steps=6);page.mouse.up();wait();assert shot()!=before and not page.locator('#popup').is_visible();page.click('#reset');wait();assert shot()==before
  page.click('#pan');page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+40,y+20,steps=5);page.mouse.up();wait();assert shot()!=before;page.click('#pan');page.click('#reset');wait();assert shot()==before
  page.mouse.move(x,y);page.mouse.wheel(0,-200);wait();assert int(page.locator('#zoom').input_value())>100;page.click('#reset');wait();assert shot()==before
  assert not errors,errors
  results.append({'viewport':width,'checks':'camera 12 angoli, top, reset, griglia, pareti, centro, 3 popup+intenti, cella via pixel, ispezione e V1/V2, drag, pan, wheel, no JS error','distinct_views':len(hashes),'errors':errors})
  page.close()
 browser.close()
print(json.dumps(results,indent=2));(P/'test-results.json').write_text(json.dumps(results,indent=2))
