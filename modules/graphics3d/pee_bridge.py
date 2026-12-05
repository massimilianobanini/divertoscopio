"""RC05: conversion of an already authorized PEE V0.4D player view only.
Never pass master state, full snapshots or internal IDs. No live operations.
Source shape: fog_of_war.view / CombatSession.player_output('view').
"""
from hashlib import sha256
import json, math, re

PROP_TYPES={'desk','fireplace','stove','rug','screen','throne','banner','well','stalagmite','crystal','mine_cart','rails','support_beam','anvil','stool','washbasin','jail_bars','bunk','wash_tub','guard_desk','food_tray','ship_wheel','mast','capstan','rope_coil','porthole','display_case','pedestal','statue','painting','rope_barrier','checkout','shelf','shopping_cart','fridge','display_counter','office_desk','office_chair','computer','filing_cabinet','printer','school_desk','blackboard','locker','book_cart','lectern','hospital_bed','iv_stand','wheelchair','medical_cabinet','patient_monitor','conveyor','pipe_valve','industrial_motor','workbench','pallet','control_console','cryo_pod','airlock_panel','server_rack','cargo_pod','pine','oak','bush','boulder','mountain_rock','fallen_log','tent','campfire','streetlamp','fountain','bollard','street_sign','market_stall','bridge_rail','wagon','car','truck','motorcycle','boat','railcar','magic_sparks','magic_ring','magic_burst'}

def canonical(v):
    return json.dumps(v,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False)
def digest(v): return sha256(canonical(v).encode()).hexdigest()[:20]
def ident(s):
    if not isinstance(s,str) or not re.fullmatch(r'[\w.:-]{1,80}',s,flags=re.ASCII): raise ValueError('ID pubblico non valido')
    return s
def at(v):
    if not isinstance(v,list) or len(v)!=3 or any(type(n) is not int or abs(n)>10000 for n in v):raise ValueError('coordinate')
    return v[:]
def label(v):
    if not isinstance(v,str) or len(v)>300:raise ValueError('etichetta')
    return v
GENERATED = {'types': {'humanoid': ['visual_scale', 'color', 'accent', 'pose', 'species', 'role', 'body', 'hair', 'beard', 'headwear', 'armor', 'hand', 'offhand', 'back', 'skin', 'hair_color', 'marking', 'garment'], 'creature': ['visual_scale', 'color', 'accent', 'pose', 'family', 'horns', 'wings', 'tail', 'pattern']}, 'enums': {'species': ['human', 'dwarf', 'elf', 'halfling', 'gnome', 'half_elf', 'half_orc', 'orc', 'tiefling', 'dragonborn', 'goliath', 'goblin', 'kobold', 'aasimar', 'firbolg', 'tabaxi', 'tortle', 'construct', 'drow', 'troll', 'werewolf', 'vampire', 'hag', 'giant', 'gnoll', 'lizardfolk'], 'role': ['commoner', 'barbarian', 'bard', 'cleric', 'druid', 'fighter', 'monk', 'paladin', 'ranger', 'rogue', 'sorcerer', 'warlock', 'wizard', 'artificer', 'guard', 'cultist', 'noble', 'witch', 'bandit', 'knight', 'priest', 'assassin'], 'body': ['slender', 'average', 'sturdy'], 'hair': ['none', 'short', 'long', 'braid', 'mohawk', 'bun', 'shaved'], 'beard': ['none', 'short', 'long', 'braided'], 'headwear': ['none', 'hood', 'helmet', 'hat', 'crown', 'mask', 'circlet', 'horned_helmet', 'turban', 'greathelm', 'cap', 'hardhat', 'space_helmet', 'diving_mask'], 'armor': ['none', 'cloth', 'leather', 'chain', 'plate', 'scale', 'hide', 'brigandine', 'robes', 'lamellar', 'splint', 'padded', 'bone', 'suit', 'uniform', 'labcoat', 'scrubs', 'space_suit', 'tactical_vest'], 'hand': ['none', 'sword', 'axe', 'hammer', 'mace', 'dagger', 'staff', 'spear', 'bow', 'crossbow', 'wand', 'book', 'instrument', 'tool', 'scythe', 'flail', 'rapier', 'trident', 'club', 'scepter', 'greatsword', 'halberd', 'whip', 'scroll', 'holy_symbol', 'net', 'tablet', 'radio', 'scanner', 'briefcase'], 'offhand': ['none', 'shield', 'book', 'orb', 'dagger', 'torch', 'tool', 'buckler', 'lantern', 'potion', 'scroll', 'holy_symbol', 'net', 'tablet', 'radio', 'scanner', 'briefcase'], 'back': ['none', 'cape', 'pack', 'quiver', 'cloak', 'satchel', 'oxygen_pack', 'jetpack'], 'family': ['canine', 'feline', 'bear', 'boar', 'horse', 'deer', 'rat', 'spider', 'scorpion', 'snake', 'lizard', 'crocodile', 'bird', 'bat', 'dragon', 'wyvern', 'ooze', 'elemental', 'golem', 'treant', 'specter', 'insect', 'fish', 'tentacled', 'skeleton', 'zombie', 'manticore', 'raptor', 'tyrannosaur', 'triceratops', 'pterosaur', 'animated_armor', 'insect_swarm', 'spider_swarm', 'hydra', 'griffin', 'centaur', 'minotaur', 'ghost', 'mummy', 'wraith', 'giant_snake', 'chimera', 'basilisk', 'giant_octopus', 'giant_centipede', 'harpy', 'sphinx', 'roc', 'shambling_mound', 'floating_eye', 'fungal_humanoid', 'shark', 'ray', 'crab', 'jellyfish', 'elephant', 'rhinoceros', 'ankylosaur', 'mantis'], 'pose': ['standing', 'crouched', 'alert', 'combat', 'casting', 'running'], 'horns': ['none', 'short', 'long'], 'wings': ['none', 'small', 'large'], 'tail': ['none', 'short', 'long'], 'pattern': ['plain', 'striped', 'spotted'], 'marking': ['none', 'scar', 'tattoo', 'warpaint', 'freckles', 'rune'], 'garment': ['none', 'tabard', 'sash', 'tunic', 'fur', 'coat', 'skirt']}, 'colors': ['color', 'skin', 'hair_color', 'accent'], 'scale': [0.65, 1.25]}
def generated_variant(t,v):
    if not isinstance(v,dict) or set(v)-set(GENERATED['types'][t]) or ('species' if t=='humanoid' else 'family') not in v:raise ValueError('anatomia/parametri miniatura')
    for k,x in v.items():
        if k=='visual_scale':
            if type(x) not in (int,float) or not math.isfinite(x) or not .65<=x<=1.25:raise ValueError('scala miniatura')
        elif k in GENERATED['colors']:
            if not isinstance(x,str) or not re.fullmatch(r'#[a-fA-F0-9]{6}',x):raise ValueError('colore miniatura')
        elif not isinstance(x,str) or x not in GENERATED['enums'][k]:raise ValueError('parametro miniatura')
VOLUME_EFFECTS={'radiant', 'poison', 'fire', 'lightning', 'arcane', 'shadow', 'mist', 'frost'}
ACTOR_MODELS={'humanoid','creature','hero','marker','goblin','rat','civilian','guard','skeleton_guard','wolf','spider'}
def actor_appearance(data):
    if not isinstance(data,dict) or set(data)-{'type','facing','variant'} or not isinstance(data.get('type'),str) or data['type'] not in ACTOR_MODELS:raise ValueError('aspetto attore non valido')
    t=data['type'];f=data.get('facing',0);v=data.get('variant',{})
    if type(f) not in (int,float) or not math.isfinite(f) or abs(f)>360 or not isinstance(v,dict):raise ValueError('aspetto attore non valido')
    if t in GENERATED['types']:
        generated_variant(t,v)
        return dict(type=t,facing=f,variant=json.loads(canonical(v)))
    keys=set() if t=='marker' else {'visual_scale'}
    if t in {'civilian','guard','skeleton_guard','goblin'}:keys.add('color')
    if t in {'civilian','guard','skeleton_guard'}:keys.update({'equipment','robe'})
    if t=='skeleton_guard':keys.add('aged')
    if set(v)-keys:raise ValueError('variante attore non valida')
    for k,val in v.items():
        if k=='visual_scale' and (type(val) not in (int,float) or not math.isfinite(val) or not .65<=val<=1.25):raise ValueError('scala attore')
        if k=='color' and (not isinstance(val,str) or not re.fullmatch(r'#[a-fA-F0-9]{6}',val)):raise ValueError('colore attore')
        if k=='equipment' and val not in ('none','sword','staff'):raise ValueError('equipaggiamento attore')
        if k in ('aged','robe') and type(val) is not bool:raise ValueError('variante attore')
    return dict(type=t,facing=f,variant=json.loads(canonical(v)))

def convert(view,scene,*,narrative_entities=(), surface_materials=None, actor_appearances=None, edge_materials=None, volume_effects=None, surface_relief=None):
    """Square grids with discrete authorized surface and air cells; reject unsupported geometry.
    Caller must authenticate player authorization. No discovery/visibility computed here.
    Additional narrative entities must be separately authorized by Master and use stable public IDs.
    """
    ident(scene)
    if set(view)-{'grid','cells','actors','walls','volumes','links','basis'} or not {'grid','cells','actors','walls','volumes','links','basis'}<=set(view):raise ValueError('attesa proiezione tattica PEE, non snapshot')
    if set(view['grid'])-{'kind','size','unit','size_m','diagonal'}:raise ValueError('campo griglia inatteso')
    if view['grid']['kind']!='square':raise ValueError('geometria non supportata: usare il visualizzatore PEE originale')
    scale=float(view['grid']['size_m'])
    if not math.isfinite(scale) or not 0<scale<=100:raise ValueError('scala')
    cells=[];entities=[];edges=[]; known={}
    for c in view['cells']:
        if set(c)-{'at','z','surface','cost','label','visibility','illumination'}:raise ValueError('campo cella inatteso')
        if type(c.get('surface')) is not bool:raise ValueError('superficie non valida')
        pos=at(c['at']);vis=c['visibility']
        if vis not in ('visible_at_last_observation','memory'):raise ValueError('visibilità')
        if type(c['z']) is not int or abs(c['z'])>10000000:raise ValueError('quota')
        item={'at':pos,'z':c['z']/1000,'label':label(c['label']),'memory':vis=='memory'}
        if not c['surface']:item['surface']=False
        if 'illumination' in c:
            if c['illumination'] not in ('bright','dim','darkvision','self'):raise ValueError('illuminazione non valida')
            if vis!='memory':item['illumination']=c['illumination']
        if tuple(pos) in known:raise ValueError('cella duplicata')
        known[tuple(pos)]=item;cells.append(item)
    if not cells:raise ValueError('vista vuota')
    if surface_materials is not None:
        if not isinstance(surface_materials,dict):raise ValueError('materiali autorizzati')
        positions={','.join(map(str,c['at'])):c for c in cells}
        for k,material in surface_materials.items():
            if k not in positions or positions[k].get('surface') is False or positions[k]['memory'] or material not in ('wood','rough_stone','marble','stone','concrete','tile','carpet','grass','dirt','sand','snow','asphalt','cobble'):raise ValueError('materiale superficie non autorizzato')
            positions[k]['material']=material
    # Explicit visual-only corner offsets in millimetres, relative to the PEE cell centre.
    # Never infer a slope from centre heights or names; no new cells or collision geometry.
    if surface_relief is not None:
        if not isinstance(surface_relief,dict):raise ValueError('rilievo autorizzato')
        positions={','.join(map(str,c['at'])):c for c in cells}
        bound=min(1000,math.floor(scale*450))
        for k,offsets in surface_relief.items():
            c=positions.get(k)
            if c is None or c['memory'] or c.get('surface') is False or c.get('material') not in ('grass','dirt','sand','snow','rough_stone'):raise ValueError('rilievo superficie non autorizzato')
            if not isinstance(offsets,list) or len(offsets)!=4 or any(type(n) is not int or abs(n)>bound or abs(round(c['z']*1000)+n)>10000000 for n in offsets):raise ValueError('quote rilievo non valide')
            c['relief_mm']=offsets[:]
        # Profiled neighbouring cells must agree at the shared edge. Non-profiled
        # cells remain discrete; no invented transition across an unknown edge.
        for c in cells:
            if 'relief_mm' not in c:continue
            x,y,f=c['at'];z=round(c['z']*1000)
            for dx,dy,i,j,k,l in ((1,0,1,2,0,3),(0,1,3,2,0,1)):
                other=known.get((x+dx,y+dy,f))
                if other is None or 'relief_mm' not in other:continue
                oz=round(other['z']*1000);a=c['relief_mm'];b=other['relief_mm']
                if (z+a[i],z+a[j])!=(oz+b[k],oz+b[l]):raise ValueError('bordo rilievo incoerente')
    if actor_appearances is not None and not isinstance(actor_appearances,dict):raise ValueError('aspetti autorizzati')
    appearances={} if actor_appearances is None else dict(actor_appearances)
    ids=set()
    for actor in view['actors']:
        if set(actor)-{'at','z','label','footprint','visibility'}:raise ValueError('campo attore inatteso')
        pos=at(actor['at']);vis=actor['visibility'];name=label(actor['label'])
        if vis not in ('owned','memory','visible_at_last_observation') or tuple(pos) not in known or type(actor['z']) is not int or abs(actor['z'])>10000000 or (vis!='memory' and known[tuple(pos)]['memory']):raise ValueError('attore o quota non supportati')
        fp=actor['footprint']
        if not isinstance(fp,list) or not 1<=len(fp)<=64 or any(not isinstance(q,list) or len(q)!=2 or any(type(n) is not int or abs(n)>8 for n in q) for q in fp) or [0,0] not in fp or len(set(map(tuple,fp)))!=len(fp):raise ValueError('impronta attore non valida')
        # Never pass a cell beyond the authorised projection. A partial footprint is omitted,
        # not expanded or interpreted as a complete footprint. The anchor must be known.
        full=all((pos[0]+dx,pos[1]+dy,pos[2]) in known and (vis=='memory' or not known[(pos[0]+dx,pos[1]+dy,pos[2])]['memory']) for dx,dy in fp)
        # Labels not unique in PEE. Reject collisions; never guess persistent identity.
        aid='hero' if vis=='owned' else 'known-'+digest(name)
        if aid in ids:raise ValueError('identità ambigua: usare mappa PEE originale')
        ids.add(aid);entities.append(dict(id=aid,type='hero' if vis=='owned' else 'marker',at=pos,label=name,description='Ultima osservazione autorizzata.',memory=vis=='memory',owned=vis=='owned',facing=0,offset=[0,0],state='',variant={}))
        if len(fp)>1 and full:entities[-1]['footprint']=sorted(fp)
        if aid in appearances:
            if vis=='memory':raise ValueError('aspetto attuale di attore ricordato')
            entities[-1].update(actor_appearance(appearances.pop(aid)))
        elif actor_appearances is not None:
            # Explicit mode: do not infer species or equipment from label, even for owned actor.
            entities[-1]['type']='marker'
        if actor['z']/1000!=known[tuple(pos)]['z']:entities[-1]['z']=actor['z']/1000
    if appearances:raise ValueError('aspetto non autorizzato per attore assente')
    for w in view['walls']:
        if set(w)-{'a','direction','low','high','open','label'}:raise ValueError('campo muro inatteso')
        p=at(w['a']);d=tuple(at(w['direction']));directions={(1,0,0):'E',(-1,0,0):'W',(0,1,0):'S',(0,-1,0):'N'}
        if d not in directions or tuple(p) not in known or type(w['open']) is not bool or type(w['low']) is not int or type(w['high']) is not int or w['low']>=w['high']:raise ValueError('barriera non supportata')
        if max(abs(w['low']),abs(w['high']))>10000000:raise ValueError('quota barriera')
        # Preserve authorised height bounds, not hidden collision or opacity flags.
        q=[a+b for a,b in zip(p,d)];eid='edge-'+digest(sorted([p,q]));
        if any(e['id']==eid for e in edges):raise ValueError('barriere sovrapposte non supportate')
        # Prefer a stable orientation when both endpoints are authorized.
        if tuple(q) in known and q<p:p=q;d=tuple(-n for n in d)
        edges.append(dict(id=eid,at=p,dir=directions[d],memory=known[tuple(p)]['memory'],state='open' if w['open'] else 'wall',bottom_m=w['low']/1000,top_m=w['high']/1000))
    if edge_materials is not None:
        if not isinstance(edge_materials,dict):raise ValueError('materiali barriere autorizzati')
        byid={e['id']:e for e in edges}
        for k,m in edge_materials.items():
            if k not in byid or byid[k]['memory'] or byid[k]['state']!='wall' or m not in ('wood','stone','metal','plaster'):raise ValueError('materiale barriera non autorizzato')
            byid[k]['material']=m
    # Observed volumes: wireframe per known cell, not a declaration of physical solidity.
    for vol in view['volumes']:
        if set(vol)!={'label','cells','low','high'} or not isinstance(vol['cells'],list) or not vol['cells'] or type(vol['low']) is not int or type(vol['high']) is not int or not -10000000<=vol['low']<vol['high']<=10000000:raise ValueError('volume non supportato')
        name=label(vol['label']);positions=[at(p) for p in vol['cells']]
        if len({tuple(p) for p in positions})!=len(positions) or any(tuple(p) not in known for p in positions):raise ValueError('volume fuori osservazione')
        for p in positions:
            eid='volume-'+digest([name,p,vol['low'],vol['high']]);
            if eid in ids:raise ValueError('volume ambiguo')
            ids.add(eid);entities.append(dict(id=eid,type='volume',at=p,label=name,description='Ingombro osservato da '+str(vol['low']/1000)+' a '+str(vol['high']/1000)+' m; contorno indicativo, nessuna collisione o solidità dedotta.',memory=known[tuple(p)]['memory'],owned=False,facing=0,offset=[0,0],state='',z=vol['low']/1000,variant={'height_m':(vol['high']-vol['low'])/1000}))
    # Explicit, public per-cell IDs; no area, effect or source inferred from labels.
    if volume_effects is not None:
        if not isinstance(volume_effects,dict):raise ValueError("effetti autorizzati")
        volumes={e["id"]:e for e in entities if e["type"]=="volume" and not e["memory"]}
        for k,style in volume_effects.items():
            if k not in volumes or not isinstance(style,str) or style not in VOLUME_EFFECTS:raise ValueError("effetto volume non autorizzato")
            volumes[k]["variant"]["effect"]=style
    # Known links are annotated at both endpoints, never rendered as invented stair geometry.
    modes={'walk':'cammino','fly':'volo','climb':'arrampicata','jump':'salto','fall':'caduta'}
    for link in view['links']:
        if set(link)!={'a','b','z1','z2','mode'} or link['mode'] not in modes:raise ValueError('collegamento non supportato')
        a,b=at(link['a']),at(link['b'])
        if a==b or tuple(a) not in known or tuple(b) not in known or type(link['z1']) is not int or type(link['z2']) is not int:raise ValueError('estremi collegamento non noti')
        if max(abs(link['z1']),abs(link['z2']))>10000000:raise ValueError('quota collegamento')
        for p,q,side in ((a,b,'partenza'),(b,a,'arrivo')):
            eid='link-'+digest([a,b,link['z1'],link['z2'],link['mode'],side]);
            if eid in ids:raise ValueError('collegamento duplicato')
            ids.add(eid);entities.append(dict(id=eid,type='marker',at=p,label=f'{side.capitalize()}: {modes[link["mode"]]} — {q} · {(link["z2"] if side=="partenza" else link["z1"])/1000:g} m',description=f'Estremo di {side} di un collegamento diretto; altro estremo {q}, modalità {modes[link["mode"]]}. Nessuna geometria o percorribilità dedotta; chiedere al Master.',memory=known[tuple(p)]['memory'],owned=False,facing=0,offset=[.22,.22],state='',variant={}))
            entities[-1]['link']={'from':a,'to':b,'from_z':link['z1']/1000,'to_z':link['z2']/1000,'mode':link['mode'],'role':'start' if side=='partenza' else 'end'}
            endpoint_z=(link['z1'] if side=='partenza' else link['z2'])/1000
            if endpoint_z!=known[tuple(p)]['z']:entities[-1]['z']=endpoint_z
    # Keep known endpoints selectable even when several share one cell. Display offsets are not physical coordinates.
    groups={}
    for e in entities:
        if 'link' in e:groups.setdefault(tuple(e['at']),[]).append(e)
    for group in groups.values():
        group.sort(key=lambda e:e['id'])
        if len(group)>1:
            for i,e in enumerate(group):
                theta=2*math.pi*i/len(group);e['offset']=[round(.30*math.cos(theta),6),round(.30*math.sin(theta),6)]
    allowed={'id','type','at','label','description','memory','owned','facing','variant','offset','state'}
    for e in narrative_entities:
        if set(e)!=allowed or tuple(at(e['at'])) not in known or e['owned'] is not False or e['id'] in ids:raise ValueError('overlay narrativo non valido')
        if type(e['memory']) is not bool or (known[tuple(e['at'])]['memory'] and not e['memory']):raise ValueError('overlay non attuale in cella ricordata')
        if e['type'] not in {'skeleton','door_wood','door_stone','stairs','rubble','moss','bag','key','arrow','chest','torch','marker','wall','barrel','crate','table','chair','altar','pillar','ladder','rat','goblin','bookshelf','brazier','civilian','guard','skeleton_guard','wolf','spider','bed','bench','wardrobe'}|PROP_TYPES|set(GENERATED['types']):raise ValueError('tipo overlay')
        if e['type'] in GENERATED['types']:
            generated_variant(e['type'],e['variant'])
        else:
            if not isinstance(e['variant'],dict) or set(e['variant'])-{'aged','robe','broken','color','height_m','visual_scale','equipment'}:raise ValueError('variante overlay')
            for k,v in e['variant'].items():
                if e['type'] in PROP_TYPES and k not in ('visual_scale','color'):raise ValueError('variante prop')
                if k=='visual_scale':
                    if e['type'] not in {'hero','goblin','rat','civilian','guard','skeleton_guard','wolf','spider'}|PROP_TYPES or type(v) not in (int,float) or not math.isfinite(v) or not .65<=v<=1.25:raise ValueError('scala visuale')
                elif k=='equipment':
                    if e['type'] not in ('civilian','guard','skeleton_guard') or v not in ('none','sword','staff'):raise ValueError('equipaggiamento visuale')
                elif k=='height_m':
                    if e['type']!='ladder' or type(v) not in (int,float) or not math.isfinite(v) or not .15<=v<=12:raise ValueError('altezza scala')
                elif k=='color':
                    if not isinstance(v,str) or not re.fullmatch(r'#[a-fA-F0-9]{6}',v):raise ValueError('colore overlay')
                elif type(v) is not bool:raise ValueError('variante overlay')
        if e['state'] not in ('','closed','open','ajar','locked','unknown','empty'):raise ValueError('stato overlay')
        if type(e['facing']) not in (int,float) or not math.isfinite(e['facing']) or abs(e['facing'])>360:raise ValueError('orientamento overlay')
        if not isinstance(e['offset'],list) or len(e['offset'])!=2 or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>.5 for v in e['offset']):raise ValueError('offset overlay')
        ident(e['id']);label(e['label']);label(e['description']);ids.add(e['id']);entities.append(json.loads(canonical(e)))
    out=dict(schema=1,scene=scene,scale=scale,basis='Ultima proiezione PEE autorizzata; quote celle e attori autorizzate; quote dei muri e dei volumi osservati; modelli illustrativi, non misure tattiche.',cells=sorted(cells,key=lambda c:c['at']),entities=sorted(entities,key=lambda e:e['id']),edges=sorted(edges,key=lambda e:e['id']))
    out['revision']='v-'+digest(out);return out


ATTACK_FAMILIES=set(['canine', 'feline', 'bear', 'boar', 'horse', 'deer', 'rat', 'lizard', 'crocodile', 'dragon', 'mantis', 'giant_octopus', 'giant_centipede', 'jellyfish', 'spider', 'scorpion', 'snake', 'giant_snake', 'hydra', 'manticore'])
def _gesture_actor(e,kind):
    return e['type']=='humanoid' or (kind=='attack' and e['type']=='creature' and e['variant'].get('family') in ATTACK_FAMILIES)

def exchange(previous, current, scene, event, *, previous_entities=(), current_entities=(), animate_step=False, previous_materials=None, current_materials=None, previous_appearances=None, current_appearances=None, previous_edge_materials=None, current_edge_materials=None, previous_volume_effects=None, current_volume_effects=None, action_cue=None, previous_relief=None, current_relief=None):
    """Produce a client delta from two separately authorized projections. No PEE mutation.
    None means no visible change and no visual cue. An explicit supported stationary actor cue may use the same revision and empty operations. Caller owns event IDs, authorization and delivery.
    """
    ident(event)
    if type(animate_step) is not bool:raise ValueError('animazione')
    a=convert(previous,scene,narrative_entities=previous_entities,surface_materials=previous_materials,actor_appearances=previous_appearances,edge_materials=previous_edge_materials,volume_effects=previous_volume_effects,surface_relief=previous_relief)
    b=convert(current,scene,narrative_entities=current_entities,surface_materials=current_materials,actor_appearances=current_appearances,edge_materials=current_edge_materials,volume_effects=current_volume_effects,surface_relief=current_relief)
    if action_cue is not None:
        if animate_step or not isinstance(action_cue,dict) or set(action_cue)!={'actor','kind'} or type(action_cue['kind']) is not str or action_cue['kind'] not in ('attack','cast'):raise ValueError('gesto visivo non valido')
        actor=ident(action_cue['actor'])
        # Only actual projected actors, not narrative overlay props. No target or hit outcome.
        if actor in {e['id'] for e in (*previous_entities,*current_entities)}:raise ValueError('gesto su overlay non supportato')
        before=next((x for x in a['entities'] if x['id']==actor),None);after=next((x for x in b['entities'] if x['id']==actor),None)
        if not before or not after or before['memory'] or after['memory'] or not _gesture_actor(before,action_cue['kind']) or not _gesture_actor(after,action_cue['kind']) or before['type']!=after['type'] or any(before.get(k)!=after.get(k) for k in ('at','offset','z','facing','variant','footprint')):raise ValueError('attore non disponibile per gesto')
    if a==b and action_cue is None:return None
    if a['scale']!=b['scale']:raise ValueError('scala cambiata: inviare vista completa')
    ops=[]
    for k in ('cells','entities','edges'):
        def key(x):return ','.join(map(str,x['at'])) if k=='cells' else x['id']
        before={key(x):x for x in a[k]};after={key(x):x for x in b[k]}
        if len(before)!=len(a[k]) or len(after)!=len(b[k]):raise ValueError('identità duplicata')
        for i in sorted(before.keys()-after.keys()):ops.append(dict(collection=k,op='remove',id=i))
        for i in sorted(after):
            if before.get(i)!=after[i]:ops.append(dict(collection=k,op='upsert',id=i,value=after[i]))
    out=dict(schema=1,scene=scene,base=a['revision'],revision=b['revision'],event=event,basis=b['basis'],ops=ops)
    if animate_step:
        if any(len(x['footprint'])!=1 for v in (previous,current) for x in v['actors'] if x['visibility']=='owned'):raise ValueError('animazione multicella non supportata')
        # Master must certify the direct step; client checks visible endpoints and barriers again.
        from_entity=next((x for x in a['entities'] if x['owned']),None);to_entity=next((x for x in b['entities'] if x['owned']),None)
        if not from_entity or not to_entity:raise ValueError('passo non visibile')
        p,q=from_entity['at'],to_entity['at']
        if p[2]!=q[2] or sum(abs(p[i]-q[i]) for i in (0,1))!=1:raise ValueError('passo non ortogonale')
        known=[next((c for c in v['cells'] if c['at']==pt),None) for v in (a,b) for pt in (p,q)]
        if any(c is None or c['memory'] or not c.get('surface',True) or 'relief_mm' in c for c in known) or len({c['z'] for c in known})!=1:raise ValueError('passo non visibile o non orizzontale')
        z=known[0]['z']
        if from_entity.get('z',z)!=z or to_entity.get('z',z)!=z:raise ValueError('quota passo')
        directions={'N':(0,-1),'S':(0,1),'E':(1,0),'W':(-1,0)}
        for v in (a,b):
            for w in v['edges']:
                dx,dy=directions[w['dir']];target=[w['at'][0]+dx,w['at'][1]+dy,w['at'][2]]
                if w['state']!='open' and {tuple(w['at']),tuple(target)}=={tuple(p),tuple(q)}:raise ValueError('barriera sul passo')
        out['motion']='step'
    if action_cue is not None:out['cue']=dict(action_cue)
    return out


def export_authorized(session, observer, scene, *, master=False, narrative_entities=(), surface_materials=None, actor_appearances=None, edge_materials=None, volume_effects=None, surface_relief=None):
    """Trusted Master host only: fetch via the real CombatSession player boundary.
    Never provide the raw session or a master snapshot to a browser. This flag
    is not user authentication; the caller owns observer authorization.
    """
    if master is not True:raise ValueError('solo Master')
    return convert(session.player_output(observer,'view',master=True),scene,narrative_entities=narrative_entities,surface_materials=surface_materials,actor_appearances=actor_appearances,edge_materials=edge_materials,volume_effects=volume_effects,surface_relief=surface_relief)


def publish_authorized(session, observer, scene, path, *, master=False, narrative_entities=(), surface_materials=None, actor_appearances=None, edge_materials=None, volume_effects=None, surface_relief=None):
    """Atomically replace a player-safe file for the optional local read-only viewer.
    Fail closed before writing if export fails. No PEE mutation or action handling.
    Only the trusted host chooses the output path; never accept it from a player.
    """
    import os,tempfile
    from pathlib import Path
    view=export_authorized(session,observer,scene,master=master,narrative_entities=narrative_entities,surface_materials=surface_materials,actor_appearances=actor_appearances,edge_materials=edge_materials,volume_effects=volume_effects,surface_relief=surface_relief)
    path=Path(path);tmp=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,prefix='.graphics-view-',suffix='.tmp',delete=False) as f:
            tmp=f.name;f.write(canonical(view));f.flush();os.fsync(f.fileno())
        os.replace(tmp,path);tmp=None
    finally:
        if tmp is not None:os.unlink(tmp)
    return view['revision']
