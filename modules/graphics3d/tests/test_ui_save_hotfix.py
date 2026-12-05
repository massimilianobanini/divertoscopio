"""Deterministic browser save/reload and delayed file read regression. Synthetic player-safe data."""
from pathlib import Path
import json, os, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
html=Path(sys.argv[1]).read_text()
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
# More than the old 5 MB file ceiling, still within the bounded receipt budget.
script=r'''
const S=require('./src/state.js');const fs=require('node:fs');
let v={schema:1,scene:'qa-long',revision:'v0',scale:1.5,basis:'fixture sintetica',cells:[{at:[0,0,0],memory:false,label:'Cella',z:0}],entities:[],edges:[]};let s=new S.Store(v);
for(let i=1;i<=50000;i++)s.apply({schema:1,scene:v.scene,base:s.view.revision,revision:'v'+i,event:'e'+i,basis:v.basis,ops:[]});
let save={format:'graphics3d-save',schema:1,store:s.export(),prefs:{style:'stone',quality:'standard',grid:true,cut:true,lighting:true,shadows:true,animate:false},mode:'grid',step:0,demo:false,floor:0,followFloor:true,camera:null};fs.writeFileSync(process.argv[1],JSON.stringify(save));
'''
with tempfile.TemporaryDirectory() as td:
 pth=Path(td)/'long.json';subprocess.run(['node','-e',script,str(pth)],cwd=root,check=True)
 assert 5_000_000<pth.stat().st_size<48_000_000
 expected=json.loads(pth.read_text());first=json.loads(expected['store']['receipts'][0][1]);last=json.loads(expected['store']['receipts'][-1][1]);
 with sync_playwright() as pw:
  browser=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}),headless=True,args=['--disable-webgl'])
  p=browser.new_page(viewport={'width':1000,'height':900},reduced_motion='reduce',accept_downloads=True);p.set_default_timeout(15000)
  errs=[];net=[];p.on('pageerror',lambda e:errs.append(str(e)));p.route('**/*',lambda r:(net.append(r.request.url),r.abort()))
  p.set_content(html);p.click('[data-mode=grid]');p.click('#start');p.click('#exchange summary')
  p.locator('#import').set_input_files(pth);p.wait_for_function('()=>GraphicsDiagnostics.revision === "v50000"');assert p.evaluate('GraphicsDiagnostics.snapshot().store.receipts.length')==50000
  def apply(obj):
   p.locator('#incoming').fill(json.dumps(obj));p.click('#apply')
  apply(first);assert 'Replay ignorato' in p.locator('#notice').inner_text();apply(last);assert 'Replay ignorato' in p.locator('#notice').inner_text()
  new={**last,'event':'e50001','base':'v50000','revision':'v50001'};apply(new);assert 'Limite ricevute' in p.locator('#notice').inner_text();assert p.evaluate('GraphicsDiagnostics.revision')=='v50000'
  # Browser export, download and import: exercise the real UI, not just Store.restore.
  with p.expect_download() as di:p.click('#export')
  exported=Path(td)/'export.json';di.value.save_as(exported);actual=json.loads(exported.read_text());assert actual['store']==expected['store']
  apply({**expected['store']['view'],'scene':'qa-temp','revision':'temp'});assert p.evaluate('GraphicsDiagnostics.revision')=='temp'
  p.locator('#import').set_input_files(exported);p.wait_for_function('()=>GraphicsDiagnostics.revision === "v50000" && GraphicsDiagnostics.snapshot().store.receipts.length===50000')
  # Delayed file reads must not replace a more recent manual view; simulate scheduling only.
  p.evaluate('''()=>{window.__readFile=File.prototype.text;File.prototype.text=function(){return new Promise(resolve=>{window.__completeRead=()=>window.__readFile.call(this).then(resolve)})}}''')
  p.locator('#import').set_input_files(pth);p.wait_for_function('()=>typeof window.__completeRead === "function"')
  newview={**expected['store']['view'],'scene':'qa-newer','revision':'newer'};apply(newview);assert p.evaluate('GraphicsDiagnostics.revision')=='newer'
  p.evaluate('window.__completeRead()');p.wait_for_timeout(250);assert p.evaluate('GraphicsDiagnostics.revision')=='newer';p.evaluate('()=>{File.prototype.text=window.__readFile;}')
  # Invalid receipt with an extra field is rejected without replacing the active view.
  bad={**expected,'store':{'view':{**expected['store']['view'],'revision':'v1'},'receipts':[[first['event'],json.dumps({**first,'secret':'QA'},sort_keys=True,separators=(',',':'))]]}};apply(bad);assert 'Importazione rifiutata' in p.locator('#notice').inner_text();assert p.evaluate('GraphicsDiagnostics.revision')=='newer'
  # Oversized 3D geometry falls back to grid after the authorised delta, not a rejected state.
  p.click('#openMenu');p.click('[data-mode=detail]');p.click('#start');p.wait_for_function('()=>GraphicsDiagnostics.backend === "software"')
  p.locator('#exchange').evaluate('(x)=>{x.open=true}')
  mini={'type':'humanoid','at':[0,0,0],'label':'<img src="https://example.invalid/x">','description':'QA','memory':False,'owned':False,'facing':0,'offset':[0,0],'state':'','variant':{'species':'human','role':'guard','hand':'sword'}}
  delta={'schema':1,'scene':'qa-newer','base':'newer','revision':'large','event':'large-event','basis':newview['basis'],'ops':[{'collection':'entities','op':'upsert','id':f'a{i}','value':{**mini,'id':f'a{i}'}} for i in range(250)]}
  apply(delta);p.wait_for_function('()=>GraphicsDiagnostics.mode === "grid"');assert p.evaluate('GraphicsDiagnostics.revision')=='large';assert p.evaluate('GraphicsDiagnostics.snapshot().store.view.entities.length')==250;assert 'Limite complessità 3D' in p.locator('#notice').inner_text();assert p.locator('img[src="https://example.invalid/x"]').count()==0
  assert not errs,errs;assert not net,net;browser.close()
 report={'receipts':50000,'old_ceiling_bytes':5000000,'import_bytes':pth.stat().st_size,'export_bytes':exported.stat().st_size,'replay_old_and_latest':'PASS','atomic_limit':'PASS','file_roundtrip':'PASS','delayed_file_read':'PASS','invalid_receipt':'PASS','3d_budget_grid_fallback':'PASS','literal_markup':'PASS','page_errors':len(errs),'network_requests':len(net)}
 (out/'save-hotfix.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
