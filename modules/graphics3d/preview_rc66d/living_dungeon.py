"""RC61-G6/I4 private candidate. Trusted Master calendar; no background execution.
Exploration cadence is an opt-in approximation, never an initiative scheduler.
"""
from pathlib import Path
import sys
from copy import deepcopy
P=Path(__file__).resolve().parent
from world_clock import WorldClock
from pee.tactical_movement import footprint,overlap

KINDS={'door','light_off','alarm','reinforcement','mechanism','hazard','ritual','faction','npc_activity'}
MAX_EVENTS=4096

class LivingDungeon(WorldClock):
    def __init__(self,controller,interval_ms=6000,mode='narrative',adaptive=False):
        super().__init__(controller,interval_ms,mode)
        self.events={};self.adaptive=bool(adaptive);self.last_decision={};self.skipped=0;self.decisions=0
    def _boundary(self):
        return not self.active and not self.controller.pending and not self.controller.started and not self.paused
    def _due(self):
        ready=[e for e in self.events.values() if e['status']=='scheduled' and e['due_ms']<=self.elapsed_ms]
        return min(ready,key=lambda e:(e['due_ms'],e['id'])) if ready else None
    def schedule(self,event_id,kind,delay_ms,*,payload=None,after=None,revision):
        if not self._boundary() or self._due() or revision!=self.controller.session.revision:raise ValueError('confine Master richiesto')
        if not isinstance(event_id,str) or not 1<=len(event_id)<=128 or event_id in self.events or len(self.events)>=MAX_EVENTS:raise ValueError('ID/budget evento')
        if kind not in KINDS or type(delay_ms) is not int or not 1<=delay_ms<=86400000:raise ValueError('tipo o ritardo')
        if payload is None:payload={}
        if type(payload) is not dict:raise ValueError('payload')
        if kind in ('door','light_off'):
            if set(payload)!=({'id','open'} if kind=='door' else {'id'}) or not isinstance(payload['id'],str) or (kind=='door' and type(payload['open']) is not bool):raise ValueError('payload geometrico')
        elif set(payload)-{'description'} or not isinstance(payload.get('description',''),str) or len(payload.get('description',''))>500:raise ValueError('payload narrativo')
        if after is not None:
            if after not in self.events:raise ValueError('causa sconosciuta')
            parent=self.events[after]
            if parent['status']=='cancelled':raise ValueError('causa annullata')
            due=parent['resolved_ms']+delay_ms if parent['status']=='resolved' else None
            if due is not None and due<=self.elapsed_ms:raise ValueError('scadenza nel passato')
        else:due=self.elapsed_ms+delay_ms
        self.events[event_id]={'id':event_id,'kind':kind,'payload':deepcopy(payload),'after':after,'delay_ms':delay_ms,'due_ms':due,'status':'scheduled' if due is not None else 'waiting'}
    def advance(self,ms,*,source,sequence,revision):
        # Check authority even if a calendar event is already waiting.
        if type(sequence) is not int or sequence!=self.sequence+1 or revision!=self.controller.session.revision:raise ValueError('evento obsoleto o duplicato')
        if type(ms) is not int or not 0<ms<=3600000 or source!=self.mode or self.mode=='combat':raise ValueError('durata o sorgente')
        if self._due():return {'accepted':False,'reason':'paused_or_pending'}
        deadlines=[e['due_ms'] for e in self.events.values() if e['status']=='scheduled']
        cap=min(ms,min(deadlines)-self.elapsed_ms) if deadlines else ms
        r=super().advance(cap,source=source,sequence=sequence,revision=revision)
        if r['accepted']:
            r['remaining_ms']=ms-r['used_ms'] if self.mode=='narrative' else 0
            r['calendar_due']=bool(self._due())
        return r
    def set_mode(self,mode):
        if self._due():raise ValueError('evento pendente')
        return super().set_mode(mode)
    def combat_completed(self,round_id,*,receipt,revision):
        if self._due():raise ValueError('evento pendente')
        return super().combat_completed(round_id,receipt=receipt,revision=revision)
    def master_event(self):
        # PRIVATE: never send this record, its ID, deadline or payload to player.
        if self.controller.pending or self.controller.started:return None
        return deepcopy(self._due())
    def resolve_event(self,event_id,decision,receipt,*,revision):
        e=self._due();c=self.controller
        if self.paused or c.pending or c.started or not e or e['id']!=event_id or revision!=c.session.revision or decision not in ('execute','cancel') or not isinstance(receipt,str) or not receipt.strip():raise ValueError('risoluzione evento Master non valida')
        if decision=='execute':
            p=e['payload'];s=c.session.scene.s
            if e['kind']=='door':
                w=s['walls'].get(p['id'])
                if w is None or w['secret'] or not w['blocks']:raise ValueError('porta non autorizzata per questo modulo')
                if not p['open'] and any({tuple(w['a']),tuple(w['b'])}<=footprint(a,tuple(a['at'])) and overlap(w['low'],w['high'],a['z'],a['z']+a['height']) for a in s['actors'].values()):raise ValueError('porta occupata')
                c.cmd('wall_state',id=p['id'],open=p['open'])
            elif e['kind']=='light_off':
                if p['id'] not in s['lights']:raise ValueError('luce sconosciuta')
                c.cmd('light_remove',id=p['id'])
            # Other kinds: Master attests resolution, not automatic spawn/damage/knowledge transfer.
        return self._finalize_event(e,decision,receipt)
    def cancel_event(self,event_id,receipt,*,revision):
        # Master can prevent a future event before its deadline at a safe boundary.
        e=self.events.get(event_id)
        if not self._boundary() or self._due() or not e or e['status'] not in ('waiting','scheduled') or revision!=self.controller.session.revision or not isinstance(receipt,str) or not receipt.strip():raise ValueError('annullamento Master non valido')
        return self._finalize_event(e,'cancel',receipt)
    def _finalize_event(self,e,decision,receipt):
        e['status']='resolved' if decision=='execute' else 'cancelled';e['resolved_ms']=self.elapsed_ms;e['receipt']=receipt
        # A child becomes due only after the actual resolution of its causal parent.
        stack=[e]
        while stack:
            parent=stack.pop()
            for child in self.events.values():
                if child['after']!=parent['id'] or child['status']!='waiting':continue
                if parent['status']=='cancelled':child['status']='cancelled';child['resolved_ms']=self.elapsed_ms;stack.append(child)
                else:child['due_ms']=self.elapsed_ms+child['delay_ms'];child['status']='scheduled'
        return {'status':e['status'],'kind':e['kind']}
    def _eligible(self,i):
        if not self.adaptive or i not in self.last_decision:return True
        c=self.controller;s=c.session.scene.s;a=s['actors'][i]['at'];h=s['actors'][c.hero_id]['at'];m=c.memory[i]
        if m.last_seen is not None or (a[2]==h[2] and max(abs(a[0]-h[0]),abs(a[1]-h[1]))<=8):return True
        wait=30000 if a[2]==h[2] else 60000
        return self.elapsed_ms-self.last_decision[i]>=wait
    def step(self):
        if self._due():
            if self.paused or self.controller.pending or self.controller.started:raise ValueError('decisione pendente')
            return {'status':'master_required','pending_kind':'calendar'}
        if not self.active or self.paused or self.mode=='combat' or self.controller.pending:raise ValueError('ciclo non disponibile')
        c=self.controller
        if not c.started and not self._eligible(c.actor):
            # No free action/reaction reset, observation, or movement for a skipped actor.
            self.skipped+=1;c.cursor+=1
            if c.cursor==len(c.roster):c.cursor=0;c.round_id+=1;self.active=False
            return {'status':'cycle_complete' if not self.active else 'next_actor','skipped':True}
        return super().step()
    def _finish_actor(self,result):
        self.last_decision[self.controller.actor]=self.elapsed_ms;self.decisions+=1
        return super()._finish_actor(result)
    def public_clock(self):
        # Fixed pulse cadence only; never publish secret event schedule or actor roster.
        r=super().public_clock();r['paused']=r['paused'] or bool(self._due());return r
