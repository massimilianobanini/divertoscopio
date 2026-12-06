"""Experimental native-hex projection adapter. Caller must supply an authorized PEE view.
No movement, discovery, visibility calculation or state mutation. Fallback on unsupported geometry.
"""
import math, json, re
from pee_bridge import at, label, ident, actor_appearance, canonical, digest
KINDS={'hex_pointy','hex_flat'}
DIR={(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(1,-1,0),(-1,1,0)}
MATERIALS={'wood','rough_stone','marble','stone','concrete','tile','carpet','grass','dirt','sand','snow','asphalt','cobble'}
PROPS={'pine','oak','bush','fallen_log','moss','pillar','crate','table','chair','bench','bed','altar','wardrobe','barrel','boulder','torch'}
def strict(o,required,optional=()):
    if not isinstance(o,dict) or not set(required)<=set(o) or set(o)-set(required)-set(optional):raise ValueError('schema non supportato: usare PEE originale')
def mm(v):
    if type(v) is not int or abs(v)>10000000:raise ValueError('quota')
    return v/1000
def convert57(raw,scene,*,appearances=None,materials=None,props=()):
    ident(scene);strict(raw,('grid','cells','actors','walls','volumes','links','basis'))
    g=raw['grid'];strict(g,('kind','size_m','size','unit','diagonal'))
    if g['kind'] not in KINDS or g['diagonal']!='orthogonal' or g['unit'] not in ('m','ft'):raise ValueError('topologia non supportata: usare PEE originale')
    scale=float(g['size_m']);size=float(g['size']);
    if not math.isfinite(scale) or not .001<=scale<=100 or not math.isfinite(size) or abs(scale-size*(.3048 if g['unit']=='ft' else 1))>1e-8:raise ValueError('scala')
    for k in ('cells','actors','walls','volumes','links'):
        if not isinstance(raw[k],list) or len(raw[k])>2500:raise ValueError('limite')
    if raw['volumes'] or raw['links']:raise ValueError('volumi o collegamenti: usare PEE originale')
    label(raw['basis']);cells=[];known={};entities=[];walls=[];ids=set();occupied=set()
    for c in raw['cells']:
        strict(c,('at','z','surface','cost','label','visibility'),('illumination',))
        p=at(c['at']);v=c['visibility'];z=mm(c['z'])
        if v not in ('memory','visible_at_last_observation') or type(c['surface']) is not bool or tuple(p) in known or abs(z/scale)>100000:raise ValueError('cella non valida')
        a=dict(at=p,z=z,label=label(c['label']),memory=v=='memory',surface=c['surface'])
        if 'illumination' in c:
            if c['illumination'] not in ('bright','dim','darkvision','self'):raise ValueError('luce')
            if not a['memory']:a['illumination']=c['illumination']
        known[tuple(p)]=a;cells.append(a)
    if not cells:raise ValueError('vista vuota')
    if materials is not None:
        if not isinstance(materials,dict):raise ValueError('materiali')
        lookup={','.join(map(str,p)):v for p,v in known.items()}
        for k,m in materials.items():
            if k not in lookup or lookup[k]['memory'] or not lookup[k]['surface'] or m not in MATERIALS:raise ValueError('materiale non autorizzato')
            lookup[k]['material']=m
    if appearances is not None and not isinstance(appearances,dict):raise ValueError('aspetti')
    a=dict(appearances or {})
    for t in raw['actors']:
        strict(t,('at','z','label','footprint','visibility'));p=at(t['at']);q=tuple(p);v=t['visibility'];name=label(t['label']);z=mm(t['z'])
        if v not in ('owned','memory','visible_at_last_observation') or q not in known or (v!='memory' and known[q]['memory']) or t['footprint']!=[[0,0]] or q in occupied or abs(z/scale)>100000:raise ValueError('attore/impronta/stack non supportato: usare PEE originale')
        aid='hero' if v=='owned' else 'known-'+digest(name)
        if aid in ids:raise ValueError('identità ambigua')
        e=dict(id=aid,type='marker',at=p,label=name,description='Ultima osservazione autorizzata.',memory=v=='memory',owned=v=='owned',facing=0,offset=[0,0],state='',variant={},z=z)
        if aid in a:
            if e['memory']:raise ValueError('aspetto ricordato non autorizzato')
            e.update(actor_appearance(a.pop(aid)))
        entities.append(e);ids.add(aid);occupied.add(q)
    if a:raise ValueError('aspetto fuori vista')
    if not isinstance(props,(list,tuple)) or len(props)>2500:raise ValueError('arredi')
    for p in props:
        strict(p,('id','type','at','label','facing','variant'));q=tuple(at(p['at']))
        if ident(p['id']) in ids or p['type'] not in PROPS or q not in known or q in occupied or known[q]['memory'] or not known[q]['surface']:raise ValueError('arredo non autorizzato')
        if type(p['facing']) not in (int,float) or not math.isfinite(p['facing']) or abs(p['facing'])>360:raise ValueError('orientamento')
        strict(p['variant'],(),('color','visual_scale'))
        for k,v in p['variant'].items():
            if k=='color' and (not isinstance(v,str) or not re.fullmatch(r'#[a-fA-F0-9]{6}',v)):raise ValueError('colore')
            if k=='visual_scale' and (type(v) not in (int,float) or not math.isfinite(v) or not .65<=v<=1.25):raise ValueError('scala visuale')
        e=dict(**json.loads(canonical(p)),description='Arredo illustrativo esplicito.',memory=False,owned=False,offset=[0,0],state='',z=known[q]['z']);entities.append(e);ids.add(p['id']);occupied.add(q)
    wids=set()
    for w in raw['walls']:
        strict(w,('a','direction','low','high','open','label'));p=at(w['a']);d=tuple(at(w['direction']));lo,hi=mm(w['low']),mm(w['high'])
        if tuple(p) not in known or d not in DIR or type(w['open']) is not bool or not lo<hi or max(abs(lo/scale),abs(hi/scale))>100000:raise ValueError('barriera non supportata')
        q=[x+y for x,y in zip(p,d)];wid='wall-'+digest([sorted([p,q]),lo,hi]);
        if wid in wids:raise ValueError('barriera duplicata')
        wids.add(wid);walls.append(dict(id=wid,at=p,direction=list(d),bottom_m=lo,top_m=hi,open=w['open'],memory=known[tuple(p)]['memory'],label=label(w['label'])))
    out=dict(schema='pee-hex-57',scene=scene,topology=g['kind'],scale=scale,basis='Ultima osservazione PEE autorizzata; modelli illustrativi.',cells=sorted(cells,key=lambda x:x['at']),entities=sorted(entities,key=lambda x:x['id']),walls=sorted(walls,key=lambda x:x['id']))
    out['revision']='v-'+digest(out);return out
