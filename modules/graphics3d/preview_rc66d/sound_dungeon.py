"""RC61-G8 private acoustic/event adapter. Gameplay attenuation, not physical acoustics.
Trusted Master only. No sound source/roster/calendar details in player projection.
"""
from pathlib import Path
import sys,heapq
from copy import deepcopy
P=Path(__file__).resolve().parent; ROOT=P.parent
from clock_restore import LivingDungeon,load_clock,save_clock
from npc_policy import neighbors

MAX_SOUNDS=4096

def acoustic_routes(s,source,budget,doors,passages):
    if s['grid']['kind']!='square':raise ValueError('solo griglia quadrata')
    # Explicitly registered acoustic openings only; never assume a teleport transmits sound.
    links={}
    for i,cost in passages.items():
        l=s['links'].get(i)
        if l is None:raise ValueError('collegamento acustico sconosciuto')
        a,b=tuple(l['a']),tuple(l['b']);links.setdefault(a,[]).append((b,cost));links.setdefault(b,[]).append((a,cost))
    cells={tuple(c['at']):c for c in s['cells'].values() if c['surface']}
    for a,items in links.items():
        for p in (a,*(q for q,_ in items)):
            if p not in cells:
                c=s['cells'].get(','.join(map(str,p)))
                if c is None:raise ValueError('apertura senza cella PEE')
                cells[p]=c
    if source not in cells:raise ValueError('origine acustica sconosciuta')
    solid={tuple(p) for v in s['volumes'].values() if v['opaque'] and v['blocks'] for p in v['cells'] if tuple(p) in cells and v['low']<=cells[tuple(p)]['z'] and v['high']>=cells[tuple(p)]['z']+2000}
    barriers={}
    for i,w in s['walls'].items():
        a,b=tuple(w['a']),tuple(w['b'])
        if a not in cells or b not in cells or w['open'] or not (w['opaque'] or w['blocks']):continue
        # Any intersecting wall is conservatively blocking, unless explicitly registered as a transmitting door.
        z=min(cells[a]['z'],cells[b]['z'])
        if w['high']<=z or w['low']>=z+2000:continue
        k=frozenset((a,b));cost=doors.get(i)
        if k not in barriers:barriers[k]=cost
        elif cost is None or barriers[k] is None:barriers[k]=None
        else:barriers[k]=max(cost,barriers[k])
    if source in solid:raise ValueError('origine in volume pieno')
    distances={source:0};parent={source:None};queue=[(0,source)]
    while queue:
        d,p=heapq.heappop(queue)
        if d!=distances[p]:continue
        adjacent=[]
        for q in neighbors(p):
            if q not in cells or not cells[p]['surface'] or not cells[q]['surface'] or cells[p]['z']!=cells[q]['z']:continue
            cost=barriers.get(frozenset((p,q)),0)
            if cost is not None:adjacent.append((q,1+cost))
        # Explicit acoustic passages do not override a closed wall on the same level.
        for q,cost in links.get(p,[]):
            extra=barriers.get(frozenset((p,q)),0)
            if extra is not None:adjacent.append((q,cost+extra))
        for q,cost in sorted(adjacent):
            if q in solid:continue
            nd=d+cost
            if nd<=budget and nd<distances.get(q,float('inf')):
                distances[q]=nd;parent[q]=p;heapq.heappush(queue,(nd,q))
    return distances,parent

class SoundDungeon(LivingDungeon):
    def configure_sound(self,*,doors=None,passages=None,teams=None,ttl_ms=30000):
        if not self._boundary() or self._due():raise ValueError('confine Master richiesto')
        if hasattr(self,'sound_log'):raise ValueError('configurazione già attiva')
        s=self.controller.session.scene.s
        doors=doors or {};passages=passages or {};teams=teams or {}
        for registry,valid in ((doors,s['walls']),(passages,s['links'])):
            if type(registry) is not dict or any(k not in valid or type(v) is not int or not 1<=v<=100 for k,v in registry.items()):raise ValueError('registro acustico')
        if type(teams) is not dict or any(k not in self.controller.roster or not isinstance(v,str) or not v for k,v in teams.items()):raise ValueError('squadre')
        if type(ttl_ms) is not int or not 1000<=ttl_ms<=600000:raise ValueError('durata allerta')
        self.sound_config={'doors':dict(doors),'passages':dict(passages),'teams':dict(teams),'ttl_ms':ttl_ms}
        self.sound_log={};self.alerts={};self.sound_moves=0
    def emit(self,event_id,origin,budget,*,revision,receipt,kind='noise',sender=None):
        c=self.controller;s=c.session.scene.s
        if not hasattr(self,'sound_log') or not self._boundary() or self._due() or revision!=c.session.revision or not isinstance(receipt,str) or not receipt.strip():raise ValueError('autorizzazione Master richiesta')
        if not isinstance(event_id,str) or not 1<=len(event_id)<=128 or event_id in self.sound_log or len(self.sound_log)>=MAX_SOUNDS:raise ValueError('ID/budget evento')
        if type(budget) is not int or not 1<=budget<=100 or type(origin) not in (tuple,list) or len(origin)!=3 or any(type(x) is not int for x in origin) or kind not in ('noise','alarm'):raise ValueError('rumore non valido')
        source=tuple(origin);teams=self.sound_config['teams']
        if kind=='alarm':
            if sender not in teams or tuple(s['actors'][sender]['at'])!=source or not self._alert(sender):raise ValueError('allarme senza precedente indizio uditivo')
        elif sender is not None:raise ValueError('mittente non previsto')
        d,parent=acoustic_routes(s,source,budget,self.sound_config['doors'],self.sound_config['passages'])
        recipients=[]
        facts=s.get('combat_ext',{}).get('facts',{})
        for i in c.roster:
            if i==sender or facts.get(i,{}).get('incapacitated'):continue
            p=tuple(s['actors'][i]['at'])
            if p not in d:continue
            # Only direction of first acoustic edge, never source coordinates or a vision record.
            q=parent[p];direction=[q[j]-p[j] for j in range(3)] if q is not None else None
            heard_kind='alarm' if kind=='alarm' and teams.get(i)==teams[sender] else 'noise'
            self.alerts[i]={'kind':heard_kind,'direction':direction,'heard_at':list(p),'expires_ms':self.elapsed_ms+self.sound_config['ttl_ms'],'heard_ms':self.elapsed_ms}
            recipients.append(i)
        self.sound_log[event_id]={'kind':kind,'origin':list(source),'budget':budget,'sender':sender,'heard':recipients,'time_ms':self.elapsed_ms,'receipt':receipt}
        return {'heard_count':len(recipients),'reachable_cells':len(d)}
    def _alert(self,i):
        a=getattr(self,'alerts',{}).get(i)
        return a if a and a['expires_ms']>self.elapsed_ms else None
    def _eligible(self,i):
        return bool(self._alert(i)) or super()._eligible(i)
    def _sound_proposal(self,i,request):
        # Preserve visual pursuit and attacks; sound never overwrites visual last_seen.
        a=self._alert(i);c=self.controller
        if not a or request['proposal']['mode'] not in ('idle','patrol') or a['direction'] is None or c.session.scene.s.get('combat_ext',{}).get('facts',{}).get(i,{}).get('incapacitated'):return None
        v=c.session.player_output(i,'view',master=True)
        own=next(q for q in v['actors'] if q['visibility']=='owned');p=tuple(own['at'])
        if own['footprint']!=[[0,0]] or list(p)!=a['heard_at']:return None
        d=a['direction'];q=tuple(p[j]+d[j] for j in range(3))
        if d[2] or abs(d[0])+abs(d[1])!=1:return None
        known=next((x for x in v['cells'] if tuple(x['at'])==q and x['surface'] and x['z']==own['z']),None)
        # No movement based on an unseen acoustic route. Known closed registered doors can be proposed.
        barriers=[w for w in v['walls'] if not w['open'] and w['low']<=own['z']<w['high'] and frozenset((tuple(w['a']),tuple(x+y for x,y in zip(w['a'],w['direction']))))==frozenset((p,q))]
        if barriers:
            s=c.session.scene.s
            matches=[j for j in self.sound_config['doors'] if j in s['walls'] and not s['walls'][j]['secret'] and not s['walls'][j]['open'] and frozenset((tuple(s['walls'][j]['a']),tuple(s['walls'][j]['b'])))==frozenset((p,q))]
            if len(matches)==1 and len(barriers)==1:return {'action':'open_door_proposal','mode':'investigate_sound','door':matches[0]}
            return None
        if not known:return None
        if any(q==(x['at'][0]+dx,x['at'][1]+dy,x['at'][2]) for x in v['actors'] if x['visibility'] not in ('memory','owned') for dx,dy in x['footprint']):return None
        if any(list(q) in x['cells'] and x['low']<=own['z']<x['high'] for x in v['volumes']):return None
        return {'action':'move','mode':'investigate_sound','step':{'to':list(q),'height_m':known['z']/1000}}
    def step(self):
        # Defer all non-sound steps to the tested original scheduler.
        c=self.controller
        if self._due() or not self.active or self.paused or self.mode=='combat' or c.pending or not self._alert(c.actor):return super().step()
        if not c.started:c.start()
        req=c.plan();p=self._sound_proposal(c.actor,req)
        if p is None:
            r=c.execute(req)
        else:
            i=c.actor
            if p['action']=='open_door_proposal':
                c.pending={'kind':'master_decision','actor':i,'proposal':p};return {'status':'master_required','pending_kind':'master_decision'}
            for j,f in list(c.session.scene.s.get('combat_ext',{}).get('facts',{}).items()):
                if j!=i and i in f['hostile_to'] and f['reaction_available'] and not f['incapacitated']:c.facts(j)
            turn=c.session.scene.s['budgets'][i]['turn'];step=p['step']
            try:r0=c.cmd('combat_move',id=i,path=[step],turn=turn)
            except ValueError:
                c.pending={'kind':'master_decision','actor':i,'proposal':p,'reason':'passo acustico rifiutato dal PEE'};return {'status':'master_required','pending_kind':'master_decision'}
            if r0['reaction_pending']:c.pending={'kind':'reaction','actor':i,'step':step,'turn':turn,'windows':r0['master_proposals'],'sound_investigation':True}
            elif r0['master_proposals']:c.pending={'kind':'master_decision','actor':i,'consequences':r0['master_proposals']}
            if tuple(c.session.scene.s['actors'][i]['at'])==tuple(step['to']):self.sound_moves+=1
            r={'kind':'movement','result':r0}
        if c.pending:return {'status':'master_required','pending_kind':c.pending['kind']}
        return self._finish_actor(r)
    def resolve(self,decision,receipt,spent=()):
        c=self.controller;p=c.pending
        actor=p['actor'] if p and p.get('sound_investigation') else None
        before=tuple(c.session.scene.s['actors'][actor]['at']) if actor else None
        r=super().resolve(decision,receipt,spent)
        if actor and tuple(c.session.scene.s['actors'][actor]['at'])!=before:self.sound_moves+=1
        return r
    def authorize_door(self,*,revision,receipt):
        c=self.controller;p=c.pending
        if not self.active or self.paused or not p or p['kind']!='master_decision' or p.get('proposal',{}).get('action')!='open_door_proposal' or revision!=c.session.revision or not isinstance(receipt,str) or not receipt.strip():raise ValueError('apertura non autorizzata')
        i=p['actor'];door=p['proposal']['door'];w=c.session.scene.s['walls'].get(door)
        if i!=c.actor or not w or door not in self.sound_config['doors'] or w['open'] or w['secret'] or tuple(c.session.scene.s['actors'][i]['at']) not in (tuple(w['a']),tuple(w['b'])):raise ValueError('porta non adiacente o non autorizzata')
        # Master receipt attests checks for lock/key/action economy; PEE owns state.
        c.cmd('wall_state',id=door,open=True)
        return self.resolve('acknowledge',receipt)
