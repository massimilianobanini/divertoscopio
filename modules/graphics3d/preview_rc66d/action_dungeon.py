"""Private RC61-G10. Trusted Master action adapters, not a rules resolver.
Door orders are explicit knowledge, never inferred from hidden geometry.
All real door mutations go through PEE; narrative sounds require Master attestation.
"""
from pathlib import Path
import sys
from copy import deepcopy
P=Path(__file__).resolve().parent; ROOT=P.parent
from coordinated_dungeon import CoordinatedDungeon, NOISE, load_clock, save_clock
from sound_dungeon import acoustic_routes
from pee.tactical_movement import footprint, overlap

class ActionDungeon(CoordinatedDungeon):
    def configure_actions(self):
        if not hasattr(self,'action_noise') or not self._boundary() or self._due() or self._walk_blocked() or hasattr(self,'resolved_actions'):
            raise ValueError('configurazione al confine Master')
        self.resolved_actions={}; self.door_orders={}; self.link_orders={}; self.action_review=None

    def _walk_blocked(self):
        return super()._walk_blocked() or bool(getattr(self,'action_review',None))

    def _check_context(self,revision,receipt):
        if not hasattr(self,'resolved_actions') or self._walk_blocked() or self.paused or revision!=self.controller.session.revision or not isinstance(receipt,str) or not receipt.strip() or len(receipt)>512:
            raise ValueError('autorizzazione Master richiesta')

    def _check_event(self,event_id,profile):
        if not isinstance(event_id,str) or not 1<=len(event_id)<=100 or event_id in self.resolved_actions or event_id in self.controller.session.receipts or 'action:'+event_id in self.sound_log or len(self.resolved_actions)>=4096 or not isinstance(profile,str) or profile not in NOISE or (NOISE[profile] and len(self.sound_log)>=4096):
            raise ValueError('evento o profilo non valido')

    def _actor(self,actor):
        s=self.controller.session.scene.s
        a=s['actors'].get(actor)
        if a is None or s.get('combat_ext',{}).get('facts',{}).get(actor,{}).get('incapacitated'):
            raise ValueError('attore indisponibile')
        return a

    def _door(self,actor,door,opened):
        s=self.controller.session.scene.s; a=self._actor(actor); w=s['walls'].get(door)
        if type(opened) is not bool or not w or door not in self.sound_config['doors'] or w['secret'] or not w['blocks'] or w['open']==opened:
            raise ValueError('porta non registrata o stato invariato')
        edge={tuple(w['a']),tuple(w['b'])}
        if a['footprint']!=[[0,0]] or tuple(a['at']) not in edge or not overlap(w['low'],w['high'],a['z'],a['z']+a['height']):
            raise ValueError('porta non adiacente')
        v=self.controller.session.player_output(actor,'view',master=True)
        # Do not expose a secret/unobserved door. The authoritative state is
        # checked separately from the actor's last observation.
        observed=[x for x in v['walls'] if {tuple(x['a']),tuple(p+q for p,q in zip(x['a'],x['direction']))}==edge and x['open']==w['open'] and overlap(x['low'],x['high'],a['z'],a['z']+a['height'])]
        if not observed:raise ValueError('porta non osservata nello stato richiesto')
        if not opened and any(edge<=footprint(b,tuple(b['at'])) and overlap(w['low'],w['high'],b['z'],b['z']+b['height']) for b in s['actors'].values()):
            raise ValueError('porta occupata')
        return w

    def _sound_plan(self,actor,profile,state=None):
        s=state if state is not None else self.controller.session.scene.s
        origin=tuple(self._actor(actor)['at']); budget=NOISE[profile]
        if not budget:return origin,{},{}
        d,parent=acoustic_routes(s,origin,budget,self.sound_config['doors'],self.sound_config['passages'])
        return origin,d,parent

    def _record(self,event_id,actor,kind,profile,receipt,plan,*,pee_revision=None):
        """Record an already validated action at its actual resolution time.
        No client callback, no time advance, no fabricated visual information.
        """
        origin,d,parent=plan; s=self.controller.session.scene.s; heard=[]; pending={}
        for i in self.controller.roster:
            if i==actor or s.get('combat_ext',{}).get('facts',{}).get(i,{}).get('incapacitated'):continue
            p=tuple(s['actors'][i]['at'])
            if p not in d:continue
            heard.append(i); q=parent[p]
            # A new ordinary noise must not erase a still-active allied alarm.
            if self._alert(i) and self._alert(i)['kind']=='alarm':continue
            pending[i]={'kind':'noise','direction':[q[j]-p[j] for j in range(3)] if q is not None else None,'heard_at':list(p),'expires_ms':self.elapsed_ms+self.sound_config['ttl_ms'],'heard_ms':self.elapsed_ms}
        result={'heard_count':len(heard),'reachable_cells':len(d)}
        if NOISE[profile]:
            self.sound_log['action:'+event_id]={'kind':'noise','origin':list(origin),'budget':NOISE[profile],'sender':None,'heard':heard,'time_ms':self.elapsed_ms,'receipt':receipt}
            self.alerts.update(pending)
        self.resolved_actions[event_id]={'kind':kind,'actor':actor,'profile':profile,'revision':self.controller.session.revision,'pee_revision':pee_revision,'receipt':receipt,'result':result.copy()}
        return result

    def _execute_door(self,event_id,actor,door,opened,profile,receipt):
        self._check_event(event_id,profile);self._door(actor,door,opened)
        s=self.controller.session
        # Preflight the post-transition acoustic topology, then require the real
        # PEE commit to succeed before emitting any sound.
        draft=deepcopy(s.scene.s);draft['walls'][door]['open']=opened
        plan=self._sound_plan(actor,profile,draft)
        rec=s.commit(event_id,'wall_state',expected_revision=s.revision,master=True,adapter_receipt=receipt,id=door,open=opened)
        if s.scene.s['walls'][door]['open']!=opened:
            self.action_review={'event_id':event_id,'reason':'stato porta inatteso'}
            raise ValueError('stato porta inatteso: revisione Master')
        result=self._record(event_id,actor,'door_open' if opened else 'door_close',profile,receipt,plan,pee_revision=rec['revision'])
        return {'door':rec,'noise':result}

    def commit_door(self,event_id,actor,door,opened,profile,*,revision,receipt):
        """Explicit Master authorization includes locks, keys and action economy."""
        self._authorize(revision,receipt);self._check_context(revision,receipt)
        if self.mode=='combat':raise ValueError('usa risoluzione del turno del Master')
        return self._execute_door(event_id,actor,door,opened,profile,receipt)

    def record_master_action(self,event_id,actor,kind,profile,*,revision,receipt):
        """Attested completed action, not an attack/object/ spell resolver.
        Acoustic origin is the actor, not an inferred target or remote impact.
        """
        self._authorize(revision,receipt);self._check_context(revision,receipt);self._check_event(event_id,profile)
        if kind not in ('attack','object','spell','speech'):raise ValueError('azione narrativa non supportata')
        return self._record(event_id,actor,kind,profile,receipt,self._sound_plan(actor,profile))

    def order_door(self,actor,door,opened,*,revision,receipt):
        self._authorize(revision,receipt);self._check_context(revision,receipt)
        if actor not in self.controller.roster or actor in self.door_orders or actor in self.link_orders:raise ValueError('ordine non valido o già pendente')
        self._door(actor,door,opened)
        self.door_orders[actor]={'door':door,'open':opened,'receipt':receipt}

    def _link(self,actor,link):
        a=self._actor(actor);s=self.controller.session.scene.s;l=s['links'].get(link)
        if not l or a['footprint']!=[[0,0]] or l['mode']!='climb' or l['mode'] not in a['modes'] or tuple(a['at'])!=tuple(l['a']) or a['z']!=l['z1']:
            raise ValueError('collegamento non disponibile alla posizione corrente')
        return l

    def order_link(self,actor,link,*,revision,receipt):
        """The Master attests that the NPC knows this directed link. No secret-map pathfinding."""
        self._authorize(revision,receipt);self._check_context(revision,receipt)
        if actor not in self.controller.roster or actor in self.door_orders or actor in self.link_orders:raise ValueError('ordine non valido o già pendente')
        l=self._link(actor,link)
        self.link_orders[actor]={'link':link,'from':l['a'].copy(),'to':l['b'].copy(),'receipt':receipt}

    def _eligible(self,i):
        return i in getattr(self,'door_orders',{}) or i in getattr(self,'link_orders',{}) or super()._eligible(i)

    def step(self):
        c=self.controller;i=c.actor;o=getattr(self,'door_orders',{}).get(i);l=getattr(self,'link_orders',{}).get(i)
        if not (o or l) or not self.active or self.paused or self.mode=='combat' or c.pending or self._due() or self._walk_blocked():
            return super().step()
        if not c.started:c.start()
        req=c.plan()
        if req['proposal']['mode'] in ('idle','patrol'):
            if o:
                try:self._door(i,o['door'],o['open'])
                except ValueError:p={'action':'door_order_review','mode':'door_order'}
                else:p={'action':'ordered_door','mode':'door_order','door':o['door'],'open':o['open']}
            else:
                try:
                    actual=self._link(i,l['link'])
                    if actual['a']!=l['from'] or actual['b']!=l['to']:raise ValueError('collegamento cambiato')
                except ValueError:p={'action':'link_order_review','mode':'link_order'}
                else:p={'action':'ordered_link','mode':'link_order','link':l['link']}
            c.pending={'kind':'master_decision','actor':i,'proposal':p}
            return {'status':'master_required','pending_kind':'master_decision'}
        # Combat/pursuit takes precedence over a previously issued order.
        r=c.execute(req)
        if c.pending:return {'status':'master_required','pending_kind':c.pending['kind']}
        return self._finish_actor(r)

    def resolve(self,decision,receipt,spent=()):
        c=self.controller;p=c.pending
        if p and p.get('proposal',{}).get('action') in ('ordered_door','door_order_review','ordered_link','link_order_review'):
            # Generic acknowledgement declines the order; never implies success.
            if decision!='acknowledge' or not isinstance(receipt,str) or not receipt.strip():raise ValueError('decisione Master richiesta')
            actor=p['actor'];r=super().resolve(decision,receipt,spent);self.door_orders.pop(actor,None);self.link_orders.pop(actor,None);return r
        if p and p.get('vertical_order') and p['kind']=='reaction':
            actor=p['actor'];r=super().resolve(decision,receipt,spent)
            if not c.pending or c.pending['kind']!='reaction':self.link_orders.pop(actor,None)
            return r
        return super().resolve(decision,receipt,spent)

    def authorize_ordered_link(self,*,revision,receipt,long_link_review=False):
        self._check_context(revision,receipt);c=self.controller;p=c.pending
        if type(long_link_review) is not bool or not self.active or self.mode=='combat' or not c.started or not p or p['kind']!='master_decision' or p['actor']!=c.actor or p.get('proposal',{}).get('action')!='ordered_link':raise ValueError('nessun collegamento da risolvere')
        i=c.actor;o=self.link_orders.get(i)
        if not o or p['proposal']['link']!=o['link']:raise ValueError('ordine alterato')
        l=self._link(i,o['link'])
        if l['a']!=o['from'] or l['b']!=o['to']:raise ValueError('collegamento cambiato')
        # Explicit Master long-link review; PEE remains authoritative on collision,
        # movement cost, reactions, and region/effect transitions.
        step={'to':l['b'].copy(),'height_m':l['z2']/1000,'mode':l['mode'],'long_link_review':long_link_review}
        for j,f in list(c.session.scene.s.get('combat_ext',{}).get('facts',{}).items()):
            if j!=i and i in f['hostile_to'] and f['reaction_available'] and not f['incapacitated']:c.facts(j)
        turn=c.session.scene.s['budgets'][i]['turn']
        result=c.cmd('combat_move',id=i,path=[step],turn=turn)
        if result['reaction_pending']:
            c.pending={'kind':'reaction','actor':i,'step':step,'turn':turn,'windows':result['master_proposals'],'vertical_order':True}
            return {'status':'master_required','pending_kind':'reaction'}
        self.link_orders.pop(i,None)
        if result['master_proposals']:
            c.pending={'kind':'master_decision','actor':i,'consequences':result['master_proposals']}
            return {'status':'master_required','pending_kind':'master_decision'}
        c.pending=None
        return self._finish_actor({'kind':'movement','result':result})

    def authorize_ordered_door(self,event_id,profile,*,revision,receipt):
        self._check_context(revision,receipt);c=self.controller;p=c.pending
        if not self.active or self.mode=='combat' or not c.started or not p or p['kind']!='master_decision' or p['actor']!=c.actor or p.get('proposal',{}).get('action')!='ordered_door':raise ValueError('nessun ordine porta da risolvere')
        o=self.door_orders.get(c.actor);q=p['proposal']
        if not o or (q['door'],q['open'])!=(o['door'],o['open']):raise ValueError('ordine alterato')
        result=self._execute_door(event_id,c.actor,o['door'],o['open'],profile,receipt)
        result['cycle']=self.resolve('acknowledge',receipt)
        return result

    def resolve_noisy_attack(self,event_id,profile,*,revision,receipt):
        """Master attests attack already resolved, hit or miss. No dice/damage here."""
        self._check_context(revision,receipt);self._check_event(event_id,profile);c=self.controller;p=c.pending
        if not self.active or not c.started or not p or p['kind']!='master_decision' or p['actor']!=c.actor or p.get('proposal',{}).get('action')!='attack_proposal':raise ValueError('nessun attacco pendente')
        actor=c.actor;plan=self._sound_plan(actor,profile)
        result=self.resolve('acknowledge',receipt)
        return {'cycle':result,'noise':self._record(event_id,actor,'attack',profile,receipt,plan)}
