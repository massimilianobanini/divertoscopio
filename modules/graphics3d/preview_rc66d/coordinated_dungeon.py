"""Private G9: receipt-linked movement noise and opt-in communicated rally points.
Trusted Master only. No sound from uncommitted actions, no omniscient route or spawn.
"""
from pathlib import Path
import sys
from collections import deque
P=Path(__file__).resolve().parent; ROOT=P.parent
from sound_dungeon import SoundDungeon, neighbors, load_clock, save_clock

NOISE={'quiet':2,'normal':6,'loud':18,'silent':0}

def route_known(v,goal):
    if v['grid']['kind']!='square':return None
    own=next(a for a in v['actors'] if a['visibility']=='owned')
    start=tuple(own['at']);goal=tuple(goal)
    if own['footprint']!=[[0,0]] or start[2]!=goal[2]:return None
    known={tuple(c['at']):c for c in v['cells'] if c['surface'] and c['z']==own['z'] and c['at'][2]==start[2]}
    occupied={(a['at'][0]+x,a['at'][1]+y,a['at'][2]) for a in v['actors'] if a['visibility'] not in ('memory','owned') for x,y in a['footprint']}
    occupied|={tuple(p) for x in v['volumes'] if x['low']<=own['z']<x['high'] for p in x['cells']}
    blocked={frozenset((tuple(w['a']),tuple(x+y for x,y in zip(w['a'],w['direction'])))) for w in v['walls'] if not w['open'] and w['low']<=own['z']<w['high']}
    if goal==start:return []
    prev={start:None};queue=deque([start])
    while queue and goal not in prev:
        p=queue.popleft()
        for q in neighbors(p):
            if q in prev or q not in known or q in occupied or frozenset((p,q)) in blocked:continue
            prev[q]=p;queue.append(q)
    if goal not in prev:return None
    path=[];q=goal
    while q!=start:
        path.append({'to':list(q),'height_m':known[q]['z']/1000});q=prev[q]
    return path[::-1]

class CoordinatedDungeon(SoundDungeon):
    def configure_coordination(self):
        if not hasattr(self,'sound_log') or not self._boundary() or self._due() or hasattr(self,'action_noise'):raise ValueError('configurazione al confine Master')
        self.action_noise={};self.rallies={};self.rally_orders={};self.rally_posts={};self.walk_review=None
    def _authorize(self,revision,receipt):
        if not hasattr(self,'action_noise') or not self._boundary() or self._due() or self._walk_blocked() or revision!=self.controller.session.revision or not isinstance(receipt,str) or not receipt.strip():raise ValueError('autorizzazione Master richiesta')
    def _walk_blocked(self):
        return bool(self.controller.session.scene.s.get('combat_ext',{}).get('pending') or getattr(self,'walk_review',None))
    def advance(self,ms,*,source,sequence,revision):
        if self._walk_blocked():
            if type(sequence) is not int or sequence!=self.sequence+1 or revision!=self.controller.session.revision or type(ms) is not int or not 0<ms<=3600000 or source!=self.mode or self.mode=='combat':raise ValueError('impulso non valido')
            return {'accepted':False,'reason':'paused_or_pending'}
        return super().advance(ms,source=source,sequence=sequence,revision=revision)
    def set_mode(self,mode):
        if self._walk_blocked():raise ValueError('decisione pendente')
        return super().set_mode(mode)
    def combat_completed(self,round_id,*,receipt,revision):
        if self._walk_blocked():raise ValueError('decisione pendente')
        return super().combat_completed(round_id,receipt=receipt,revision=revision)
    def public_clock(self):
        r=super().public_clock();r['paused']=r['paused'] or self._walk_blocked();return r
    def acknowledge_walk_review(self,*,revision,receipt):
        if not getattr(self,'walk_review',None) or self.controller.session.scene.s.get('combat_ext',{}).get('pending') or revision!=self.controller.session.revision or not isinstance(receipt,str) or not receipt.strip():raise ValueError('revisione Master richiesta')
        self.walk_review=None
    def noise_from_move(self,event_id,profile,*,revision,receipt):
        self._authorize(revision,receipt);s=self.controller.session
        if not isinstance(profile,str) or profile not in NOISE or not isinstance(event_id,str) or len(event_id)>118 or event_id in self.action_noise or len(self.action_noise)>=4096:raise ValueError('profilo o ricevuta duplicata')
        # Only the most recent committed tactical move, not a proposal, replay or old action.
        if not s.commands or s.commands[-1]['event_id']!=event_id or s.commands[-1]['operation']!='combat_move':raise ValueError('movimento non recente o non confermato')
        command=s.commands[-1];rec=s.receipts[event_id][1];r=rec['result'];actor=command['args']['id']
        if rec['revision']!=revision or r['reaction_pending'] or r['master_proposals'] or r['steps_completed']<=0 or command['args'].get('cause','self')!='self' or s.scene.s['actors'][actor]['at']!=r['at']:raise ValueError('movimento non risolto o non supportato')
        # The Master selects the noise profile; no automatic assumption about Stealth or magic.
        result=self.emit('move:'+event_id,r['at'],NOISE[profile],revision=revision,receipt=receipt) if NOISE[profile] else {'heard_count':0,'reachable_cells':0}
        self.action_noise[event_id]={'profile':profile,'revision':revision,'receipt':receipt,'result':result.copy()};return result
    def commit_noisy_walk(self,event_id,actor,to,profile,*,revision,receipt,disengaged=False):
        """One orthogonal walking step at a safe exploration boundary. Master chooses noise and Disengage ruling.
        A rejected or interrupted step emits no noise; the canonical move is never rolled back by acoustic failure.
        """
        self._authorize(revision,receipt);s=self.controller.session;state=s.scene.s
        if self.mode=='combat' or type(disengaged) is not bool or not isinstance(profile,str) or profile not in NOISE or not isinstance(event_id,str) or not 1<=len(event_id)<=118 or event_id in s.receipts or event_id in self.action_noise or 'move:'+event_id in self.sound_log or len(self.action_noise)>=4096 or (NOISE[profile] and len(self.sound_log)>=4096):raise ValueError('azione non supportata o duplicata')
        if actor not in state['actors'] or type(to) not in (tuple,list) or len(to)!=3 or any(type(x) is not int for x in to):raise ValueError('attore o destinazione')
        a=state['actors'][actor];target=state['cells'].get(','.join(map(str,to)))
        if tuple(to) not in neighbors(tuple(a['at'])) or not target or not target['surface'] or target['z']!=a['z']:raise ValueError('solo cammino ortogonale in piano')
        # Preflight the acoustic source for the ordinary supported case. No player receives this graph.
        if NOISE[profile]:
            from sound_dungeon import acoustic_routes
            acoustic_routes(state,tuple(to),NOISE[profile],self.sound_config['doors'],self.sound_config['passages'])
        budget=state.get('budgets',{}).get(actor)
        result=s.commit(event_id,'combat_move',expected_revision=revision,master=True,adapter_receipt=receipt,id=actor,path=[{'to':list(to),'height_m':a['z']/1000}],turn=budget['turn'] if budget else None,suppress_reactions=disengaged)
        r=result['result']
        if r['reaction_pending'] or r['master_proposals'] or not r['steps_completed']:
            if not r['reaction_pending']:self.walk_review={'event_id':event_id,'revision':result['revision']}
            return {'move':result,'noise':None,'status':'master_required'}
        try:noise=self.noise_from_move(event_id,profile,revision=s.revision,receipt=receipt)
        except ValueError as exc:return {'move':result,'noise':None,'status':'noise_pending','reason':str(exc)}
        return {'move':result,'noise':noise,'status':'complete'}
    def rally(self,alarm_id,assignments,*,revision,receipt):
        self._authorize(revision,receipt);c=self.controller;s=c.session.scene.s
        a=self.sound_log.get(alarm_id)
        if not a or a['kind']!='alarm' or alarm_id in self.rallies or len(self.rallies)>=4096 or next(reversed(self.sound_log))!=alarm_id or a['time_ms']!=self.elapsed_ms:raise ValueError('allarme non corrente')
        caller=a['sender'];teams=self.sound_config['teams']
        if caller not in teams or s['actors'][caller]['at']!=a['origin']:raise ValueError('mittente spostato')
        if type(assignments) is not dict or not assignments or len(assignments)>len(c.roster):raise ValueError('assegnazioni')
        # An authorized spoken instruction supplies a rendezvous cell, not a live hero location.
        v=c.session.player_output(caller,'view',master=True)
        known={tuple(x['at']):x for x in v['cells'] if x['surface'] and x.get('visibility')=='visible_at_last_observation'}
        used={tuple(o['goal']) for i,o in self.rally_orders.items() if i not in assignments and self.elapsed_ms<o['expires_ms']};orders={}
        for i,p in assignments.items():
            if i==caller or i not in a['heard'] or teams.get(i)!=teams[caller] or not self._alert(i) or self._alert(i)['kind']!='alarm':raise ValueError('destinatario non autorizzato')
            if type(p) not in (tuple,list) or len(p)!=3 or any(type(x) is not int for x in p):raise ValueError('cella non valida')
            goal=tuple(p)
            if goal not in known or goal not in neighbors(tuple(a['origin'])) or goal in used:raise ValueError('punto di raduno non osservato/duplicato')
            used.add(goal);orders[i]={'alarm':alarm_id,'goal':list(goal),'expires_ms':self._alert(i)['expires_ms']}
        self.rallies[alarm_id]={'caller':caller,'orders':orders,'receipt':receipt};self.rally_orders.update({i:x.copy() for i,x in orders.items()});self.rally_posts[caller]={'at':a['origin'].copy(),'expires_ms':max(x['expires_ms'] for x in orders.values())};return len(orders)
    def rally_status(self,i):
        o=getattr(self,'rally_orders',{}).get(i)
        if not o:return 'none'
        if self.elapsed_ms>=o['expires_ms']:return 'expired'
        if self.controller.session.scene.s['actors'][i]['at']==o['goal']:return 'arrived'
        return 'enroute'
    def _eligible(self,i):
        post=getattr(self,'rally_posts',{}).get(i)
        return bool(post and self.elapsed_ms<post['expires_ms']) or self.rally_status(i) in ('arrived','enroute') or super()._eligible(i)
    def step(self):
        if self._walk_blocked():raise ValueError('decisione pendente')
        c=self.controller;i=c.actor;post=getattr(self,'rally_posts',{}).get(i)
        hold=(post and self.elapsed_ms<post['expires_ms'] and c.session.scene.s['actors'][i]['at']==post['at']) or self.rally_status(i)=='arrived'
        if hold and self.active and not self.paused and self.mode!='combat' and not c.pending and not self._due():
            if not c.started:c.start()
            req=c.plan()
            if req['proposal']['mode'] in ('idle','patrol'):
                c.pending={'kind':'master_decision','actor':i,'proposal':{'action':'wait','mode':'rally_hold'}}
                return {'status':'master_required','pending_kind':'master_decision'}
            r=c.execute(req)
            if c.pending:return {'status':'master_required','pending_kind':c.pending['kind']}
            return self._finish_actor(r)
        return super().step()
    def _sound_proposal(self,i,request):
        # Preserve pursuit, attacks, remembered visual targets and search decisions.
        o=getattr(self,'rally_orders',{}).get(i);c=self.controller
        if o and self.rally_status(i)=='arrived':return None
        if o and self.rally_status(i)=='enroute' and request['proposal']['mode'] in ('idle','patrol') and not c.session.scene.s.get('combat_ext',{}).get('facts',{}).get(i,{}).get('incapacitated'):
            path=route_known(c.session.player_output(i,'view',master=True),o['goal'])
            if path:return {'action':'move','mode':'rally','step':path[0]}
        return super()._sound_proposal(i,request)
