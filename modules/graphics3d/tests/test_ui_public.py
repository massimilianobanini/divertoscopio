"""RC27 public distribution: real CSP over loopback, no network host, opt-in and portable demo."""
from pathlib import Path
import functools,http.server,threading,sys,json,os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root))) as server:
 t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
 try:
  origin=f'http://127.0.0.1:{server.server_port}'
  out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
  with sync_playwright() as pw:
   b=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}),headless=True,args=['--disable-webgl']);p=b.new_page(viewport={'width':1100,'height':1000},reduced_motion='reduce')
   errors=[];requests=[];blocked=[];responses={}
   p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url));p.on('response',lambda r:responses.update({r.url:r.status}))
   p.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else (blocked.append(route.request.url),route.abort()))
   p.goto(origin+'/index.html');p.wait_for_load_state('networkidle');initial=list(requests)
   assert not p.evaluate('GraphicsDiagnostics.rendererLoaded');assert not any(x.endswith(('library.js','renderer.js','software.js','catalog.js')) and '/assets/' in x or x.endswith(('/src/renderer.js','/src/software.js')) for x in initial)
   assert p.locator('#hostConnect,#syncLocal').count()==0
   p.click('[data-mode=text]');p.click('#start');p.wait_for_timeout(300);assert not p.evaluate('GraphicsDiagnostics.rendererLoaded');assert p.locator('#view').is_hidden();assert requests==initial
   p.click('#openMenu');p.click('[data-mode=grid]');p.click('#start');assert p.locator('#map2d rect').count()==9;assert not p.evaluate('GraphicsDiagnostics.rendererLoaded')
   p.select_option('#cellselect','2,2,0');p.get_by_role('button',name='Richiedi movimento').click();assert 'proposta_non_risolta' in p.locator('#intent').input_value();assert p.evaluate('GraphicsDiagnostics.revision')=='demo-0'
   p.click('#openMenu');p.click('[data-mode=detail]');p.click('#start');p.wait_for_function('()=>GraphicsDiagnostics.backend!==null');p.wait_for_load_state('networkidle');assert p.evaluate('GraphicsDiagnostics.backend')=='software'
   assert all(any(x.endswith(y) for x in requests) for y in ('assets/3d/library.js','src/renderer.js','src/software.js'))
   p.locator('#view').screenshot(path=str(out/'RC27-viewer-pubblico.png'))
   assert not errors,errors;assert not blocked,blocked;assert all(v==200 for v in responses.values()),responses
   def size(urls):return sum((root/url.split(origin+'/')[1]).stat().st_size for url in set(urls) if (root/url.split(origin+'/')[1]).is_file())
   report={'initial_local_requests':len(set(initial)),'initial_resource_bytes_uncompressed':size(initial),'after_detail_requests':len(set(requests)),'after_detail_resource_bytes_uncompressed':size(requests),'external_requests':len(blocked),'browser':'Chromium software forced; local HTTP, no compression; not GitHub Pages traffic'}
   p.close();p=b.new_page(viewport={'width':390,'height':844},reduced_motion='reduce');errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(Path(sys.argv[1]).read_text());assert not p.evaluate('GraphicsDiagnostics.rendererLoaded');p.click('[data-mode=grid]');p.click('#start');p.click('#labControls summary');p.select_option('#labChoice','rilievo');p.click('#loadLab');assert p.evaluate('GraphicsDiagnostics.cells')==9;assert p.locator('#hostConnect,#syncLocal').count()==0;assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1');assert not errors,errors
   p.locator('#view').screenshot(path=str(out/'RC27-mobile-emulato.png'));b.close()
   (out/'browser-public.json').write_text(json.dumps(report,indent=2));print('PASS: public real CSP, opt-in, no external requests, non-resolving intent, CPU fallback, portable/mobile layout',report)
 finally:server.shutdown();t.join()
