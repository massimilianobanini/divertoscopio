"""Trusted Master helpers; no player access to canonical state.
The host authenticates the observer and authorizes every action. Square-grid preview only.
"""
from pathlib import Path
from copy import deepcopy
from math import dist
import sys
G=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(G.parent/'pee_v04d'),str(G)]
from pee import CombatSession, SceneCombat
from pee_bridge import convert, exchange, digest, ident
from pee.ray_geometry import Rays
from pee.vision_profiles import in_cone
from pee.positions import key

def commit(s,event_id,operation,**kwargs):
    return s.commit(event_id,operation,expected_revision=s.revision,master=True,adapter_receipt='Master: decisione del controller esplorativo autorizzato',**kwargs)

def raw_projection(session,observer,*,master=False):
    if master is not True:raise ValueError('solo Master')
    v=deepcopy(session.player_output(observer,'view',master=True))
    # PEE can observe an actor through an opening without observing its floor.
    # Add an illustrative non-walkable anchor ONLY for that already observed actor.
    by={tuple(c['at']):c for c in v['cells']}
    for a in v['actors']:
        p=tuple(a['at']);c=by.get(p)
        if c is None or (c['visibility']=='memory' and a['visibility']!='memory'):
            if c is not None:v['cells'].remove(c)
            c=dict(at=list(p),z=a['z'],surface=False,cost=1,label='Posizione osservata di creatura',visibility='memory' if a['visibility']=='memory' else 'visible_at_last_observation')
            v['cells'].append(c);by[p]=c
    return v

def observed_piers(session,observer,raw,grants,previous):
    """Explicit registered masonry volumes; only ambient square scenes, same floor.
    Test exposed faces with original PEE ray geometry. Add render-only anchors.
    """
    state=session.scene.s;by={tuple(c['at']):c for c in raw['cells']};visible={p for p,c in by.items() if c['visibility']!='memory'}
    ext=state.get('vision_ext',{});forbidden=set(ext.get('concealed',[]))-set(ext.get('revealed',{}).get(observer,[]));obs=state['actors'][observer];rays=Rays(state)
    sensor=ext.get('sensors',{}).get(observer,{'heading':0,'cone':360});eye=rays.xyz(obs['at'],obs['z']+obs['eye']);scale=float(state['grid']['size_m']);result={};props=[]
    if state['ambient'] and state['grid']['kind']=='square':
        if not isinstance(grants,dict) or len(grants)>128:raise ValueError('registro ostacoli')
        for private,prop in grants.items():
            v=state['volumes'].get(private)
            if not v or not v['opaque'] or not v['blocks'] or v['secret'] or len(v['cells'])!=1:continue
            p=tuple(v['cells'][0]);h=(v['high']-v['low'])/1000
            if key(p) in forbidden or p[2]!=obs['at'][2] or not 0<h<=30 or prop.get('type')!='pillar' or tuple(prop.get('at',()))!=p or prop.get('owned') or prop.get('memory'):continue
            c=by.get(p)
            if c and c['visibility']!='memory' and c['surface']:continue # normal authorized floor/volume remains canonical
            x,y,z=rays.xyz(p,v['low']);half=scale/2;samples=[]
            for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                if (p[0]+dx,p[1]+dy,p[2]) not in visible or (eye[0]-x)*dx+(eye[1]-y)*dy<=half:continue
                for f in (.25,.5,.75):
                    for l in (-.25,0,.25):samples.append((x+dx*(half+1e-5)-dy*l*half,y+dy*(half+1e-5)+dx*l*half,z+f*h))
            if not any(dist(eye,b)<=obs['range'] and in_cone(eye,b,sensor['heading'],sensor['cone']) and rays.clear(eye,b) for b in samples):continue
            if c:raw['cells'].remove(c)
            c=dict(at=list(p),z=v['low'],surface=False,cost=1,label='Ingombro osservato',visibility='visible_at_last_observation');raw['cells'].append(c);by[p]=c
            ident(prop['id']);props.append(deepcopy(prop));result[prop['id']]={'at':list(p),'dims_m':[scale,scale,h]}
    # Keep only last-observed dimensions, not current hidden state.
    if previous:
        for e in previous['options'].get('narrative_entities',[]):
            d=previous.get('piers',{}).get(e['id']);p=tuple(e['at'])
            if not d or e['id'] in result or key(p) in forbidden or p in visible:continue
            c=by.get(p);old=next((x for x in previous['raw']['cells'] if tuple(x['at'])==p and x['label']=='Ingombro osservato' and not x['surface']),None)
            if old is None or c and c['visibility']!='memory':continue
            if c:raw['cells'].remove(c)
            raw['cells'].append(dict(deepcopy(old),visibility='memory'));by[p]=raw['cells'][-1]
            props.append(dict(deepcopy(e),memory=True));result[e['id']]=deepcopy(d)
    return props,result

def capture(session,observer,scene,*,master=False,previous=None,narrative_entities=(),actor_appearances=None,surface_materials=None,obstacle_grants=None,**kwargs):
    """Current explicit Master grants only. Remember previously supplied props outside sight.
    No arbitrary inference of hidden volume/door geometry. Previous is trusted local state.
    """
    raw=raw_projection(session,observer,master=master);ident(scene)
    piers_props,piers=observed_piers(session,observer,raw,obstacle_grants or {},previous) if obstacle_grants or previous and previous.get('piers') else ([],{})
    cells={tuple(c['at']):c for c in raw['cells']};visible={p for p,c in cells.items() if c['visibility']!='memory' and c['label'] not in ('Posizione osservata di creatura','Ingombro osservato')}
    # The caller provides all currently authorized narrative props. Never forward a live hidden prop.
    entities=[deepcopy(e) for e in narrative_entities if tuple(e['at']) in visible and not e['memory']]+piers_props
    if previous is not None:
        if previous['view']['scene']!=scene:raise ValueError('scena precedente diversa')
        ids={e['id'] for e in entities}
        for e in previous['options'].get('narrative_entities',[]):
            p=tuple(e['at'])
            if e['id'] not in ids and e['id'] not in previous.get('piers',{}) and p in cells and cells[p]['visibility']=='memory':entities.append(dict(deepcopy(e),memory=True))
    actors={'hero' if a['visibility']=='owned' else 'known-'+digest(a['label']) for a in raw['actors'] if a['visibility']!='memory'}
    opts=dict(narrative_entities=entities,actor_appearances=None if actor_appearances is None else {k:deepcopy(v) for k,v in actor_appearances.items() if k in actors},surface_materials=None if surface_materials is None else {k:v for k,v in surface_materials.items() if tuple(map(int,k.split(','))) in visible and cells[tuple(map(int,k.split(',')))]['surface']},**kwargs)
    return {'raw':raw,'options':opts,'view':convert(raw,scene,**opts),'piers':piers,'master_revision':session.revision}

def project(session,observer,scene,**kw):
    return capture(session,observer,scene,**kw)['view']

def delta(before,after,event,*,animate_step=False,action_cue=None):
    if before['view']['scene']!=after['view']['scene']:raise ValueError('scena diversa: costruire nuovo pannello')
    names={'narrative_entities':'entities','actor_appearances':'appearances','surface_materials':'materials','edge_materials':'edge_materials','volume_effects':'volume_effects','surface_relief':'relief'}
    args={prefix+'_'+names[k]:v for prefix,c in [('previous',before),('current',after)] for k,v in c['options'].items() if k in names}
    return exchange(before['raw'],after['raw'],before['view']['scene'],event,animate_step=animate_step,action_cue=action_cue,**args)
