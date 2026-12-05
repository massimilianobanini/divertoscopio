"""Read-only adapter for PEE V0.1 Dungeon.view(group) in grid mode.
No master state, no hidden endpoint coordinates, no action execution.
The room-center token is explicitly approximate, never a tactical position.
"""
from pee_bridge import ident, label, digest, canonical
from math import isfinite

DIRECTIONS={(1,0):'E',(-1,0):'W',(0,1):'S',(0,-1):'N'}

def convert_legacy(view, scene, *, scale, group_label='Gruppo'):
    ident(scene); label(group_label)
    if type(scale) not in (int,float) or not isfinite(scale) or not 0<scale<=100: raise ValueError('scala esplicita necessaria')
    if not isinstance(view,dict) or set(view)!={'current','rooms','doors'}: raise ValueError('attesa vista autorizzata PEE V0.1')
    if not isinstance(view['rooms'],list) or not 1<=len(view['rooms'])<=200 or not isinstance(view['doors'],list) or len(view['doors'])>800: raise ValueError('limite vista')
    rooms={}; occupied={}; cells=[]; edges=[]; entities=[]
    for r in view['rooms']:
        if set(r)!={'id','kind','rect'}: raise ValueError('stanza senza geometria')
        rid=ident(r['id']); name=label(r['kind']); rect=r['rect']
        if not isinstance(rect,list) or len(rect)!=5 or any(type(v) is not int or abs(v)>9990 for v in rect): raise ValueError('rettangolo')
        x,y,w,h,z=rect
        if (w,h,z)!=(3,3,0) or x%5 or y%5 or rid in rooms: raise ValueError('geometria legacy non supportata')
        rooms[rid]=(x,y,name)
        for i in range(3):
            for j in range(3):
                p=(x+i,y+j,0)
                if p in occupied: raise ValueError('collisione')
                occupied[p]=rid; cells.append(dict(at=list(p),z=0,label=name,memory=rid!=view['current']))
    if view['current'] not in rooms: raise ValueError('gruppo non localizzato')
    def marker(id, at, name, desc, *, owned=False, memory=False,state=''):
        return dict(id=id,type='hero' if owned else 'marker',at=list(at),label=name,description=desc,memory=memory,owned=owned,facing=0,offset=[0,0],state=state,variant={})
    x,y,_=rooms[view['current']];entities.append(marker('hero',(x+1,y+1,0),group_label,'Segnalino al centro della stanza; posizione interna non definita dal PEE legacy.',owned=True))
    ids=set(); pairs=set(); openings=set(); unknown=0; unknown_locked=0
    for d in view['doors']:
        if set(d)!={'id','a','b','locked'} or type(d['locked']) is not bool: raise ValueError('porta')
        did=ident(d['id']); a,b=d['a'],d['b']
        if did in ids or a==b or (a is not None and a not in rooms) or (b is not None and b not in rooms): raise ValueError('collegamento non valido')
        ids.add(did)
        if a is None or b is None:
            # Legacy reveals existence, but deliberately omits the unknown endpoint and direction.
            unknown+=1; unknown_locked+=int(d['locked']); continue
        pair=frozenset((a,b))
        if pair in pairs: raise ValueError('collegamento duplicato')
        pairs.add(pair)
        ax,ay,_=rooms[a]; bx,by,_=rooms[b]; dx,dy=bx-ax,by-ay
        if (dx,dy) not in ((5,0),(-5,0),(0,5),(0,-5)): raise ValueError('collegamento non adiacente')
        sx,sy=dx//5,dy//5; p=(ax+1+sx,ay+1+sy,0); q=(bx+1-sx,by+1-sy,0)
        # Do not create corridor cells: the legacy projection specifies a connection, not its physical shape.
        for rid,at,dir in ((a,p,DIRECTIONS[sx,sy]),(b,q,DIRECTIONS[-sx,-sy])):
            openings.add((at,dir)); other=b if rid==a else a
            name='Collegamento verso '+rooms[other][2]; desc=('Serratura bloccata.' if d['locked'] else 'Serratura non bloccata; apertura fisica non specificata.')+' Percorso e posizione interna non misurabili dal legacy.'
            entities.append(marker('link-'+digest([list(p),list(q),list(at)]),at,name,desc,memory=rid!=view['current'],state='locked' if d['locked'] else 'unknown'))
    # Outline of known rectangles only; wall heights and actual wall positions illustrative.
    for p,rid in occupied.items():
        for (dx,dy),direction in DIRECTIONS.items():
            if occupied.get((p[0]+dx,p[1]+dy,p[2]))!=rid:
                edges.append(dict(id='edge-'+digest([list(p),direction]),at=list(p),dir=direction,memory=rid!=view['current'],state='unknown' if (p,direction) in openings else 'wall'))
    basis=f'PEE V0.1: pianta schematica, segnalino al centro stanza. Contorni illustrativi; nessuna posizione o distanza tattica. Collegamenti noti senza direzione: {unknown}, di cui bloccati: {unknown_locked}.'
    out=dict(schema=1,scene=scene,scale=scale,basis=basis,cells=sorted(cells,key=lambda x:x['at']),entities=sorted(entities,key=lambda x:x['id']),edges=sorted(edges,key=lambda x:x['id']))
    out['revision']='v-'+digest(out); return out


def legacy_delta(previous,current,scene,event,*,scale,group_label='Gruppo'):
    ident(event); a=convert_legacy(previous,scene,scale=scale,group_label=group_label); b=convert_legacy(current,scene,scale=scale,group_label=group_label)
    if a==b: return None
    ops=[]
    for k in ('cells','entities','edges'):
        key=lambda x: ','.join(map(str,x['at'])) if k=='cells' else x['id']
        before={key(x):x for x in a[k]}; after={key(x):x for x in b[k]}
        for i in sorted(before.keys()-after.keys()): ops.append(dict(collection=k,op='remove',id=i))
        for i in sorted(after):
            if before.get(i)!=after[i]: ops.append(dict(collection=k,op='upsert',id=i,value=after[i]))
    return dict(schema=1,scene=scene,base=a['revision'],revision=b['revision'],event=event,basis=b['basis'],ops=ops)
