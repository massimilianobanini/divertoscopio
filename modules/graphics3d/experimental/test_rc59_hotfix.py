"""RC59 regressions: CPU particles and lost-context fallback (simulated if no GPU)."""
from build_preview import build
from playwright.sync_api import sync_playwright,expect
import os
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True)
    p=browser.new_page(viewport={'width':960,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(build());p.select_option('#scene','crowd');p.click('#open');expect(p.locator('#close')).to_be_enabled(timeout=30000)
    p.check('#fx');expect(p.locator('#metrics')).to_contain_text('12 particelle CPU');p.locator('#phase').fill('500');expect(p.locator('#metrics')).to_contain_text('12 particelle CPU')
    p.check('#gpu');expect(p.locator('#gpu')).to_be_enabled(timeout=30000)
    real=p.evaluate('PreviewDiagnostics().backend')=='webgl2'
    if real:
        p.evaluate("document.querySelector('#webgl').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()")
    else:
        p.uncheck('#gpu');p.evaluate('''() => {RC56GPU.GPU=class {draw(){return {calls:1,uploads:0,particles:12};}destroy(){window.disposedGPU=true;}};}''');p.check('#gpu');expect(p.locator('#metrics')).to_contain_text('WebGL2 sperimentale')
        p.evaluate("document.querySelector('#webgl').dispatchEvent(new Event('webglcontextlost',{cancelable:true}))")
        assert p.evaluate('disposedGPU') is True
    expect(p.locator('#cpu')).to_be_visible();expect(p.locator('#metrics')).to_contain_text('Contesto WebGL2 perso');assert p.evaluate('PreviewDiagnostics().backend')=='cpu'
    p.uncheck('#gpu');p.uncheck('#fx');expect(p.locator('#metrics')).not_to_contain_text('particelle CPU');assert not errors,errors
    print('PASS CPU particles and context loss; GPU '+('real browser context' if real else 'simulated backend only'));browser.close()
