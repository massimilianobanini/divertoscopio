"""Optional Playwright QA of the portable build, without network.
Usage: python test_preview_browser.py /tmp/preview-evidence
CHROMIUM_PATH may point to a local Chromium executable.
"""
from pathlib import Path
import sys,os,json
from build_preview import build
from playwright.sync_api import sync_playwright,expect
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}),headless=True,args=['--disable-webgl'])
    for width in (390,1280):
        p=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');errors=[];network=[]
        p.on('pageerror',lambda e:errors.append(str(e)));p.route('**/*',lambda route:(network.append(route.request.url),route.abort()))
        p.set_content(build());diag=lambda:p.evaluate('PreviewDiagnostics()')
        assert diag()['loaded']==[] and not diag()['active'];assert p.evaluate('typeof GraphicsState')=='undefined'
        def wait(id):expect(p.locator(id)).to_be_enabled(timeout=20000)
        def open_scene(scene='dungeon',top='square'):
            p.select_option('#scene',scene);p.select_option('#topology',top) if scene not in ('ramp','import') else None
            p.click('#open');wait('#close');assert diag()['active'];expect(p.locator('#status')).to_contain_text('Vista aperta')
        def close():p.click('#close');assert not diag()['active'] and diag()['scene'] is None;expect(p.locator('#display')).to_be_hidden()
        open_scene();assert len(diag()['loaded'])==5;assert p.evaluate('typeof RC54Wardrobe')=='undefined';p.select_option('#body','v2');p.select_option('#environment','v2');p.click('#apply');wait('#apply');expect(p.locator('#metrics')).to_contain_text('PG V2');expect(p.locator('#metrics')).to_contain_text('Rifiniture: 4');assert diag()['revision']=='demo-0'
        p.locator('#display').screenshot(path=str(out/f'dungeon-{width}.png'));p.click('#strike');wait('#strike');assert diag()['sequence']=='combat';expect(p.locator('#play')).to_be_disabled();p.locator('#phase').fill('500');expect(p.locator('#metrics')).to_contain_text('13 fotogrammi');close()
        open_scene('forest');p.select_option('#creature','v2');p.click('#apply');wait('#apply');expect(p.locator('#metrics')).to_contain_text('Canide V2');p.locator('#display').screenshot(path=str(out/f'forest-{width}.png'));close()
        for topology in ('hex_pointy','hex_flat'):
            open_scene('dungeon',topology);expect(p.locator('#status')).to_contain_text('esagoni nativi');expect(p.locator('#sampleControls')).to_be_hidden();p.select_option('#view','top');p.locator('#display').screenshot(path=str(out/f'{topology}-{width}.png'));p.select_option('#view','iso');close()
        open_scene('ramp');p.click('#prepare');wait('#prepare');expect(p.locator('#metrics')).to_contain_text('17 fotogrammi');assert diag()['sequence']=='ramp';p.click('#prepare');wait('#prepare');expect(p.locator('#metrics')).to_contain_text('CACHE HIT');p.locator('#phase').fill('500');p.select_option('#rampKind','canine');p.click('#prepare');wait('#prepare');expect(p.locator('#metrics')).to_contain_text('17 fotogrammi');assert diag()['cache']['entries']<=4;close()
        p.select_option('#scene','crowd');p.select_option('#crowd','30');p.select_option('#topology','square');p.click('#open');wait('#close');p.check('#fx');wait('#fx');p.check('#gpu');wait('#gpu');expect(p.locator('#metrics')).to_contain_text('fallback CPU');assert diag()['backend']=='cpu';p.locator('#phase').fill('500');close()
        p.select_option('#scene','import');v=p.evaluate("PreviewExamples.map('dungeon','hex_pointy')");p.fill('#json',json.dumps(v));p.click('#open');wait('#close');expect(p.locator('#gpu')).to_be_disabled();expect(p.locator('#sampleControls')).to_be_hidden();before=diag();p.evaluate("document.getElementById('apply').click()");expect(p.locator('#status')).to_contain_text('solo negli esempi quadrati');assert diag()['vertices']==before['vertices'];close();assert p.locator('#json').input_value()==''
        p.fill('#json',json.dumps({**v,'master_state':{'secret':'DEMO_ONLY'}}));p.click('#open');wait('#open');expect(p.locator('#status')).to_contain_text('Operazione non disponibile');assert not diag()['active']
        p.fill('#json',json.dumps({'schema':'graphics-route-58','scene':'x','mode':'pee','revision':'v1','topology':'hex_pointy','images':{}}));p.click('#open');wait('#open');expect(p.locator('#status')).to_contain_text('visualizzatore originale PEE');assert not diag()['active']
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1');assert not errors,errors;assert not network,network;p.close();print(f'PASS {width}: opt-in, square/hex, V2, combat, ramp/cache, 30 actors, CPU fallback, guarded import, no network/errors')
    b.close()
