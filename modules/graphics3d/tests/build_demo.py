"""Build a portable single-page demonstration from the candidate sources; no external resources."""
from pathlib import Path
import base64,json,re,sys
r=Path(__file__).resolve().parents[1]
output=Path(sys.argv[1]) if len(sys.argv)>1 else r.parent/'Demo-Roccanera.html'
html=(r/'index.html').read_text();html=re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]+>', '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\'; style-src \'unsafe-inline\'; img-src data:; connect-src \'none\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',html)
html=html.replace('<link rel="stylesheet" href="style.css">','<style>'+(r/'style.css').read_text()+'</style>')
assets={f.stem:'data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode() for f in (r/'assets/previews').glob('*.png')}
for name in ['state','catalog','fixture','commands','app']:
    s=(r/'src'/f'{name}.js').read_text()
    if name=='app':
        s=s.replace("'assets/previews/'+path+'.png'", "PREVIEWS[path]").replace("'assets/previews/'+p.id+'.png'", "PREVIEWS[p.id]")
        start=s.index('function loadRenderer()');end=s.index('function floorView()',start)
        s=s[:start]+"function loadRenderer(){if(window.GraphicsRenderer&&window.GraphicsSoftwareRenderer)return Promise.resolve();try{for(const [loaded,code] of [[window.GraphicsMeshes,MESH_CODE],[window.GraphicsRenderer,RENDER_CODE],[window.GraphicsSoftwareRenderer,SOFTWARE_CODE]]){if(loaded)continue;let script=document.createElement('script');script.textContent=code;document.head.append(script);}return Promise.resolve();}catch(e){return Promise.reject(e);}}\n"+s[end:]
        labs={f.stem.rsplit('-',1)[-1]:json.loads(f.read_text()) for f in sorted(f for f in (r/'fixtures').glob('asset-lab-rc*-*.json') if f.name.startswith(('asset-lab-rc09-','asset-lab-rc10-','asset-lab-rc11-','asset-lab-rc12-','asset-lab-rc13-','asset-lab-rc14-','asset-lab-rc19-','asset-lab-rc24-','asset-lab-rc25-')))}
        s='const ENCOUNTER_CODE='+json.dumps((r/'assets/encounters/catalog.js').read_text(),ensure_ascii=True)+';\nwindow.GraphicsLabs='+json.dumps(labs,ensure_ascii=True)+';\nconst PREVIEWS='+json.dumps(assets)+';\nconst MESH_CODE='+json.dumps((r/'assets/3d/library.js').read_text())+';\nconst RENDER_CODE='+json.dumps((r/'src/renderer.js').read_text())+';\nconst SOFTWARE_CODE='+json.dumps((r/'src/software.js').read_text())+';\n'+s
    if '</script' in s.lower():raise ValueError('script boundary')
    html=html.replace(f'<script src="src/{name}.js"></script>', '<script>'+s+'</script>')
output.write_text(html);print(output,output.stat().st_size)
