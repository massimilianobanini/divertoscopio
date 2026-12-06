"""Private RC61-G5/I3 candidate. A trusted Master drives time, never the renderer.
Exploration pulses schedule one decision per NPC, not a D&D combat round.
No automatic damage, reaction consumption, or wall-clock catch-up.
"""
from pathlib import Path
import sys,json,os,tempfile
from copy import deepcopy
P=Path(__file__).resolve().parent
from controller_fast import Controller

class WorldClock:
    def __init__(self,controller,interval_ms=6000,mode='narrative'):
        if type(interval_ms) is not int or not 1000<=interval_ms<=3600000:raise ValueError('intervallo')
        if mode not in ('narrative','realtime','combat'):raise ValueError('modalità')
        if controller.started or controller.pending or controller.cursor!=0:raise ValueError('richiesto confine di ciclo')
        self.controller=controller;self.interval_ms=interval_ms;self.mode=mode
        self.elapsed_ms=0;self.accumulator_ms=0;self.pulse=0;self.active=False;self.paused=False;self.sequence=0;self.combat_round=0
    def set_mode(self,mode):
        if mode not in ('narrative','realtime','combat') or self.active or self.controller.pending or self.controller.started:raise ValueError('cambio modalità non consentito')
        self.mode=mode;self.accumulator_ms=0
    def pause(self,value=True):
        self.paused=bool(value)
    def advance(self,ms,*,source,sequence,revision):
        # Sequence belongs to the trusted Master; a duplicate cannot advance time.
        if type(sequence) is not int or sequence!=self.sequence+1 or revision!=self.controller.session.revision:raise ValueError('evento obsoleto o duplicato')
        if type(ms) is not int or not 0<ms<=3600000:raise ValueError('durata')
        if source!=self.mode or self.mode=='combat':raise ValueError('sorgente temporale non valida')
        if self.paused or self.active or self.controller.pending or self.controller.started:return {'accepted':False,'reason':'paused_or_pending'}
        self.sequence=sequence
        # At most one cycle per request. Real time past a decision is not banked.
        # Narrative callers explicitly submit remaining duration after processing events.
        used=min(ms,self.interval_ms-self.accumulator_ms)
        self.elapsed_ms+=used;self.accumulator_ms+=used
        if self.accumulator_ms==self.interval_ms:
            self.accumulator_ms=0;self.pulse+=1;self.active=True
        return {'accepted':True,'due':self.active,'used_ms':used,'remaining_ms':ms-used if self.mode=='narrative' else 0,'pulse':self.pulse}
    def combat_completed(self,round_id,*,receipt,revision):
        # Called only by Master after initiative scheduler has completed the round.
        if self.mode!='combat' or self.active or self.paused or self.controller.pending or self.controller.started or type(round_id) is not int or round_id!=self.combat_round+1 or not receipt.strip() or revision!=self.controller.session.revision:raise ValueError('round non autorizzato')
        self.combat_round=round_id;self.elapsed_ms+=6000
    def step(self):
        c=self.controller
        if not self.active or self.paused or self.mode=='combat' or c.pending:raise ValueError('ciclo non disponibile')
        if not c.started:c.start()
        req=c.plan();r=c.execute(req)
        if c.pending:return {'status':'master_required','pending_kind':c.pending['kind']}
        return self._finish_actor(r)
    def _finish_actor(self,result):
        c=self.controller;c.end()
        if c.cursor==0:self.active=False
        return {'status':'cycle_complete' if not self.active else 'next_actor','result':result}
    def resolve(self,decision,receipt,spent=()):
        if not self.active or self.paused or not self.controller.pending:raise ValueError('nessuna decisione pendente')
        r=self.controller.resolve(decision,receipt,spent)
        if self.controller.pending:return {'status':'master_required','pending_kind':self.controller.pending['kind']}
        return self._finish_actor(r)
    def public_clock(self):
        return {'mode':self.mode,'elapsed_ms':self.elapsed_ms,'interval_ms':self.interval_ms,'until_event_ms':self.interval_ms-self.accumulator_ms,'paused':self.paused or self.active or bool(self.controller.pending),'combat_round':self.combat_round}
    def save(self,path):
        # Persist clock and canonical Master snapshot as one atomic private file.
        path=Path(path)
        with tempfile.TemporaryDirectory(dir=path.parent) as d:
            p=Path(d)/'controller.json';self.controller.save(p)
            clock={k:v for k,v in vars(self).items() if k!='controller'}
            fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.clock-')
            try:
                with os.fdopen(fd,'w') as f:json.dump({'schema':1,'clock':clock,'controller':json.loads(p.read_text())},f);f.flush();os.fsync(f.fileno())
                os.replace(tmp,path)
            finally:
                if os.path.exists(tmp):os.unlink(tmp)
    @classmethod
    def load(cls,path):
        path=Path(path);d=json.loads(path.read_text())
        if d['schema']!=1:raise ValueError('schema')
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            p=Path(tmp)/'controller.json';p.write_text(json.dumps(d['controller']));c=Controller.load(p)
        # Restore an in-flight cycle, without invoking the new-cycle constructor.
        obj=cls.__new__(cls);obj.controller=c;obj.__dict__.update(d['clock'])
        if (c.pending or c.started or c.cursor!=0) and not obj.active:raise ValueError('checkpoint incoerente')
        return obj
