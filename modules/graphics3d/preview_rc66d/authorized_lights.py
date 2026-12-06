"""Private Master-only export: explicit grants, current PEE observation and LOS.
Fixed omnidirectional profile lights only; no secret IDs or occluder masks exported.
"""
from math import dist
import re
from pee.ray_geometry import Rays
from pee.vision_profiles import in_cone

def export_lights(session, observer, view, grants, *, sequence, master=False):
    if master is not True: raise ValueError('solo Master')
    if type(sequence) is not int or not 1<=sequence<=2**53-1:raise ValueError('sequenza pubblica')
    raw=session.player_output(observer,'view',master=True)
    s=session.scene.s
    if s['grid']['kind']!='square': raise ValueError('solo griglia quadrata')
    current={tuple(c['at']) for c in raw['cells'] if c['visibility']!='memory'}
    public={tuple(c['at']) for c in view['cells'] if not c['memory']}
    if not public.issubset(current): raise ValueError('vista non corrente')
    if not isinstance(grants,dict) or len(grants)>4 or len(set(grants.values()))!=len(grants): raise ValueError('grant')
    o=s['actors'][observer];r=Rays(s);eye=r.xyz(o['at'],o['z']+o['eye']); ext=s.get('vision_ext',{}); sensor=ext.get('sensors',{}).get(observer,{'heading':0,'cone':360})
    result=[]
    for private,alias in sorted(grants.items()):
        if not isinstance(alias,str) or not re.fullmatch(r'light-[a-z0-9-]{1,32}',alias):raise ValueError('alias pubblico')
        l=ext.get('lights',{}).get(private)
        if not l or 'carrier' in l or l['cone']!=360 or l['dim']<=0:continue
        at=tuple(l['at'])
        if at not in current or at not in public:continue
        p=r.xyz(at,l['z'])
        if dist(eye,p)>o['range'] or not in_cone(eye,p,sensor['heading'],sensor['cone']) or not r.clear(eye,p):continue
        if l['dim']>12*view['scale']:continue # bounded renderer, omit unsupported light
        result.append(dict(id=alias,at=list(at),height_m=l['z']/1000,bright_m=l['bright'],dim_m=l['dim']))
    return dict(schema='rc64-b2-light-1',scene=view['scene'],revision=view['revision'],sequence=sequence,lights=result)
