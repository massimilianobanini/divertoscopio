"""Build the RC66-D candidate panel from player-safe view ONLY. No Master file input."""
from pathlib import Path
import argparse,json,subprocess,re
P=Path(__file__).resolve().parent;G=P.parent

def node_file(name,data):
    return json.loads(subprocess.run(['node',str(name)],input=json.dumps(data,allow_nan=False),text=True,capture_output=True,check=True).stdout)
def assets(view):return node_file(G/'chat-native/scene_assets.cjs',view)
def hd(view):
    p=node_file(P/'compile_hd.cjs',view);return {k:p[k] for k in ('scene','revision','meshes','map')}
def animation(before,delta,run=False):return node_file(P/('compile_run.cjs' if run else 'compile_motion.cjs'),[before,delta])
def validate(view,meta):
    subprocess.run(['node','-e','const S=require(process.argv[1]),M=require(process.argv[2]),d=JSON.parse(require("fs").readFileSync(0,"utf8"));M.validate(S.normalize(d.view),d.meta);',str(G/'src/state.js'),str(G/'chat-native/visual-meta.js')],input=json.dumps({'view':view,'meta':meta},allow_nan=False),text=True,check=True,capture_output=True)
def js(x):return json.dumps(x,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<','\\u003c')
def build(view,meta=None,clock=None,lights=None,*,piers=None,with_hd=True):
    meta=meta or {};validate(view,meta);a=assets(view);h=hd(view) if with_hd else None
    # An explicitly supplied pier must already be in the authorized view and anchored in a non-surface cell.
    piers=piers or {};entities={e['id']:e for e in view['entities']};cells={tuple(c['at']):c for c in view['cells']}
    for i,p in piers.items():
        e=entities.get(i);c=cells.get(tuple(p.get('at',[])));dims=p.get('dims_m',[])
        if set(p)!={'at','dims_m'} or not e or e['type']!='pillar' or e['at']!=p['at'] or not c or c.get('surface') is not False or c['memory']!=e['memory'] or c['label']!='Ingombro osservato' or len(dims)!=3 or any(type(n) not in (int,float) or not 0<n<=30 for n in dims) or dims[0]!=view['scale'] or dims[1]!=view['scale']:raise ValueError('pilastro non autorizzato')
    for packet in (clock,lights):
        if packet is not None and (packet.get('scene'),packet.get('revision'))!=(view['scene'],view['revision']):raise ValueError('metadati di revisione diversa')
    s=(P/'panel.template.html').read_text()
    params={'INITIAL_VIEW':view,'INITIAL_META':meta,'INITIAL_ASSETS':a,'INITIAL_HD':h,'INITIAL_CLOCK':clock,'INITIAL_LIGHTS':lights,'H2_PIERS':piers}
    for k,v in params.items():
        marker='__'+k+'__';assert s.count(marker)==1,k;s=s.replace(marker,js(v))
    return s
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--view',type=Path,required=True);p.add_argument('--visual-meta',type=Path);p.add_argument('--clock',type=Path);p.add_argument('--lights',type=Path);p.add_argument('--piers',type=Path);p.add_argument('--no-hd',action='store_true');p.add_argument('--out',type=Path,required=True);a=p.parse_args();load=lambda q:json.loads(q.read_text()) if q else None
    a.out.write_text(build(load(a.view),load(a.visual_meta),load(a.clock),load(a.lights),piers=load(a.piers),with_hd=not a.no_hd))
