from pathlib import Path
import argparse,json
p=Path(__file__).parent
parser=argparse.ArgumentParser(description='Build inline player-safe panel; do not invoke in text-only play.')
parser.add_argument('--view',type=Path,help='Already filtered graphics projection, never Master snapshot')
parser.add_argument('--visual-meta',type=Path,help='Optional authorized illustration metadata keyed by known public entity IDs')
parser.add_argument('--out',type=Path,default=p/'appblock.html')
a=parser.parse_args()
m=json.loads((p/'models-opt.json').read_text())
pack='const PACK='+json.dumps({k:v['opt'] for k,v in m.items()},separators=(',',':'))+';\n'
state=p/'reference/modules/graphics3d/src/state.js'
if not state.exists():state=p.parent/'src/state.js'
view=json.loads(a.view.read_text()) if a.view else None
# Prevent escaping the script context; structural validation runs in the original GraphicsState.Store.
import subprocess
if view is not None:
    subprocess.run(['node','-e','const S=require(process.argv[1]); S.normalize(JSON.parse(require("fs").readFileSync(0,"utf8")));',str(state.resolve())],input=json.dumps(view),text=True,check=True)
def safe_json(x):return json.dumps(x,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
meta=json.loads(a.visual_meta.read_text()) if a.visual_meta else {}
assets={'meshes':{},'map':{'entities':{},'cells':{},'edges':{}},'warnings':[],'bytes':0}
if view is not None:
    subprocess.run(['node','-e','const V=require(process.argv[1]),s=JSON.parse(require("fs").readFileSync(0,"utf8")); V.validate(s.view,s.meta);',str((p/'visual-meta.js').resolve())],input=json.dumps({'view':view,'meta':meta}),text=True,check=True)
    assets=json.loads(subprocess.run(['node',str(p/'scene_assets.cjs')],input=json.dumps(view),text=True,check=True,capture_output=True).stdout)
    if assets['warnings']:print('Asset non disponibili:',len(assets['warnings']))
elif meta:raise ValueError('Visual metadata requires authorized view')
initial='const INITIAL_VIEW='+safe_json(view)+';\nconst INITIAL_META='+safe_json(meta)+';\nconst INITIAL_ASSETS='+safe_json(assets)+';\n'
a.out.write_text((p/'interface.html').read_text()+'<script>\n'+state.read_text()+'\n'+(p/'visual-meta.js').read_text()+'\n'+pack+initial+(p/'runtime.js').read_text()+'</script>\n')
