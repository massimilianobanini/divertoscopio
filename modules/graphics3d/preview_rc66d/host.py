"""Explicit Master-side publication of authorized data. No service, no auto-execution.
A tick is a proposal; this module does not approve any player intent.
"""
from master_support import capture, delta
from copy import deepcopy
from authorized_lights import export_lights
from build import assets,hd,animation,validate

def clock_packet(world,view,serial):
    return {'scene':view['scene'],'revision':view['revision'],'serial':serial,**world.public_clock()}

def lights_packet(world,view,grants,serial):
    # Auxiliary non-floor actor anchors must never serve as light grants. Check exact raw cells.
    raw=world.controller.session.player_output(world.controller.hero_id,'view',master=True)
    actual={tuple(c['at']) for c in raw['cells'] if c['visibility']!='memory'}
    safe={**view,'cells':[c for c in view['cells'] if c['memory'] or tuple(c['at']) in actual]}
    return export_lights(world.controller.session,world.controller.hero_id,safe,grants,sequence=serial,master=True)

def prepare(world,*,serial,previous=None,event=None,meta=None,grants=None,animate_step=False,run=False,action_cue=None,outcome=None,incremental=True,**kwargs):
    """Trusted host after observations/decisions. `previous` stays on Master side.
    Only the returned client packet goes to the panel. Never transmit the capture.
    """
    if type(serial) is not int or not 1<=serial<=2**53-1:raise ValueError('seriale')
    c=world.controller;c.look(c.hero_id)
    current=capture(c.session,c.hero_id,c.scene_id,master=True,previous=previous,**kwargs);v=current['view'];meta=meta or {};validate(v,meta)
    p={'schema':1,'serial':serial,'scene':v['scene'],'base':previous['view']['revision'] if previous else v['revision'],'revision':v['revision'],'meta':meta,'clock':clock_packet(world,v,serial),'lights':lights_packet(world,v,grants or {},serial),'hd':hd(v),'piers':current['piers']}
    full=assets(v);current['_assets']=full;current['_serial']=serial
    if previous is not None:
        d=delta(previous,current,event or f'preview-{serial}',animate_step=animate_step,action_cue=action_cue)
        if d is not None:
            p['delta']=d;p['assets']=deepcopy(full)
            if incremental and previous.get('_assets') is not None:
                old=previous['_assets']['meshes'];reuse=[k for k,m in full['meshes'].items() if old.get(k)==m];p['assets']['reuse']=reuse;p['assets']['meshes']={k:m for k,m in full['meshes'].items() if k not in reuse}
            if animate_step or action_cue:
                clip=animation(previous['view'],d,run=run)
                if clip is not None:p['animation']=clip
    if outcome is not None:p['outcome']=outcome
    return current,p


def review_intent(world,current,intent):
    """Reject stale/unknown proposals, do not resolve. Master owns current capture."""
    v=current['view'];c=world.controller
    if current['master_revision']!=c.session.revision or not isinstance(intent,dict) or intent.get('scene')!=v['scene'] or intent.get('revision')!=v['revision'] or intent.get('status')!='proposta_non_risolta':raise ValueError('proposta obsoleta')
    kind=intent.get('kind');action=intent.get('action');target=intent.get('target')
    if not isinstance(action,str) or not 1<=len(action)<=160:raise ValueError('azione non valida')
    if kind=='clock':
        t=world.public_clock()
        if action!='advance' or intent.get('clock_serial')!=current.get('_serial') or intent.get('duration_ms')!=(t['until_event_ms'] or t['interval_ms']) or t['paused'] or t['mode']=='combat':raise ValueError('impulso non autorizzabile')
    elif kind in ('cell','move'):
        cell=next((q for q in v['cells'] if q['at']==target),None);hero=next((e for e in v['entities'] if e['owned']),None)
        if not cell:raise ValueError('cella ignota')
        if kind=='cell' and action!='inspect':raise ValueError('azione cella non valida')
        if kind=='move' and (action!='move' or cell['memory'] or cell.get('surface') is False or not hero or hero['at'][2]!=target[2]):raise ValueError('movimento non autorizzabile')
    elif kind in ('entity','interact','traverse'):
        e=next((q for q in v['entities'] if q['id']==target),None)
        if not e:raise ValueError('entita ignota')
        if kind=='entity' and action!='inspect':raise ValueError('azione entita non valida')
        if kind=='interact' and (e['owned'] or e['memory'] or e['type']=='volume' or e['id'] in current.get('piers',{})):raise ValueError('interazione non autorizzabile')
        if kind=='traverse':
            link=e.get('link');hero=next((q for q in v['entities'] if q['owned']),None)
            if action!='traverse' or e['memory'] or not link or link['role']!='start' or not hero or hero['at']!=link['from']:raise ValueError('collegamento non autorizzabile')
            c=next(q for q in v['cells'] if q['at']==hero['at'])
            if hero.get('z',c['z'])!=link['from_z']:raise ValueError('quota di partenza diversa')
    else:raise ValueError('tipo proposta non supportato: valutazione Master manuale')
    return deepcopy(intent)

def authorize_clock(world,current,intent,*,master=False,receipt):
    if master is not True or not isinstance(receipt,str) or not receipt.strip():raise ValueError('conferma Master richiesta')
    p=review_intent(world,current,intent)
    if p['kind']!='clock':raise ValueError('orologio richiesto')
    return world.advance(p['duration_ms'],source=world.mode,sequence=world.sequence+1,revision=world.controller.session.revision)

def authorize_step(world,current,intent,*,master=False,receipt,event_id,noise_profile,disengaged=False):
    if master is not True or not isinstance(receipt,str) or not receipt.strip():raise ValueError('conferma Master richiesta')
    p=review_intent(world,current,intent)
    if p['kind']!='move' or p['action']!='move':raise ValueError('movimento richiesto')
    c=world.controller
    return world.commit_noisy_walk(event_id,c.hero_id,p['target'],noise_profile,revision=c.session.revision,receipt=receipt,disengaged=disengaged)
