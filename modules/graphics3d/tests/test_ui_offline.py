"""RC27 public portable demo: offline browser, no network host, opt-in and mobile layout."""
from pathlib import Path
import sys,json,os
from playwright.sync_api import sync_playwright
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
html=Path(sys.argv[1]).read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}),headless=True,args=['--disable-webgl'])
 for width in (390,1100):
  p=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');errors=[];network=[]
  p.on('pageerror',lambda e:errors.append(str(e)));p.route('**/*',lambda route:(network.append(route.request.url),route.abort()))
  p.set_content(html);assert not p.evaluate('GraphicsDiagnostics.rendererLoaded');assert p.locator('#hostConnect,#syncLocal').count()==0
  p.click('[data-mode=text]');p.click('#start');assert not p.evaluate('GraphicsDiagnostics.rendererLoaded');assert p.locator('#view').is_hidden()
  p.click('#openMenu');p.click('[data-mode=grid]');p.click('#start');assert p.locator('#map2d rect').count()==9;assert not p.evaluate('GraphicsDiagnostics.rendererLoaded')
  p.select_option('#cellselect','2,2,0');p.get_by_role('button',name='Richiedi movimento').click();assert 'proposta_non_risolta' in p.locator('#intent').input_value();assert p.evaluate('GraphicsDiagnostics.revision')=='demo-0'
  p.click('#labControls summary');p.select_option('#labChoice','rilievo');p.click('#loadLab');assert p.evaluate('GraphicsDiagnostics.cells')==9
  p.click('#openMenu');p.click('[data-mode=detail]');p.click('#start');p.wait_for_function('()=>GraphicsDiagnostics.backend!==null');assert p.evaluate('GraphicsDiagnostics.backend')=='software'
  assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1');assert not network,network;assert not errors,errors
  p.locator('#view').screenshot(path=str(out/f'RC27-offline-{width}.png'));p.close()
 b.close()
print('PASS: offline portable demo, two viewports, text/2D zero renderer execution, CPU detail, manual proposal, relief, no network or host controls')
