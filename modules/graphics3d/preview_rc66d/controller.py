"""Private Master-scheduled multi-NPC adapter. No autonomous resolution or hidden target coordinates."""
from pathlib import Path
import sys,json,os,tempfile
from dataclasses import asdict
from copy import deepcopy
P=Path(__file__).resolve().parent; ROOT=P.parent
from master_support import CombatSession, commit, project
from npc_policy import Memory,propose
class Controller:
 def __init__(self,session,roster,memory=None,cursor=0,round_id=1,pending=None,serial=0,previous=None,started=False,action_done=False,*,hero_id,scene_id):
  self.hero_id=hero_id;self.scene_id=scene_id
  if hero_id not in session.scene.s['actors']:raise ValueError('osservatore sconosciuto')
  self.session=session;self.roster=deepcopy(roster);self.cursor=cursor;self.round_id=round_id;self.pending=pending;self.serial=serial;self.started=started;self.previous=previous;self.action_done=action_done
  self.memory={i:Memory(**(memory or {}).get(i,{})) for i in roster}
  for m in self.memory.values():
   if m.last_seen is not None:m.last_seen=tuple(m.last_seen)
  assert roster and self.hero_id not in roster and 0<=cursor<len(roster) and all(i in session.scene.s['actors'] for i in roster)
 def target_label(self,i):
  f=self.session.scene.s.get('combat_ext',{}).get('facts',{}).get(i,{})
  return self.session.scene.s['actors'][self.hero_id]['label'] if self.hero_id in f.get('hostile_to',self.roster[i]['hostile']) else None
 @property
 def actor(self):return list(self.roster)[self.cursor]
 def cmd(self,op,**kw):
  self.serial+=1;return commit(self.session,f'g3-{self.serial}',op,**kw)['result']
 def look(self,i):
  self.cmd('combat_observe',id=i);return self.session.player_output(i,'view',master=True)
 def facts(self,i,reset=False):
  spec=self.roster.get(i,{'reach':1.5,'hostile':list(self.roster)});v=self.look(i);state=self.session.scene.s;old=state.get('combat_ext',{}).get('facts',{}).get(i,{})
  names=[a['label'] for a in state['actors'].values()];assert len(names)==len(set(names))
  labels={a['label'] for a in v['actors'] if a['visibility'] not in ('memory','owned')}
  self.cmd('combat_facts',id=i,reach_m=spec['reach'],hostile_to=spec['hostile'],reaction_available=reset or old.get('reaction_available',False),incapacitated=old.get('incapacitated',False),sees={j:state['actors'][j]['label'] in labels for j in spec['hostile']})
 def start(self):
  if self.started or self.pending:raise ValueError('turno già iniziato o decisione pendente')
  i=self.actor;self.facts(i,True);turn=f'G3-R{self.round_id}-{self.cursor}'
  self.cmd('budget_reset' if i in self.session.scene.s.get('budgets',{}) else 'budget_set',id=i,turn=turn,allowance=self.roster[i]['allowance']);self.started=True
 def plan(self):
  if self.pending or not self.started or self.action_done:raise ValueError('turno non attivo o decisione pendente')
  i=self.actor;v=self.look(i);m=deepcopy(self.memory[i]);p=propose(v,self.target_label(i),m,self.roster[i]['patrol']);return {'actor':i,'revision':self.session.revision,'proposal':p}
 def execute(self,request):
  if self.pending or not self.started or self.action_done or request['actor']!=self.actor or request['revision']!=self.session.revision:raise ValueError('proposta obsoleta o turno non attivo')
  i=self.actor;v=self.session.player_output(i,'view',master=True);m=deepcopy(self.memory[i]);p=propose(v,self.target_label(i),m,self.roster[i]['patrol'])
  if request['proposal']!=p:raise ValueError('proposta alterata')
  for j in [self.hero_id,*self.roster]:self.facts(j)
  self.memory[i]=m
  if p['action']!='move':
   self.pending={'kind':'master_decision','actor':i,'proposal':p};return deepcopy(self.pending)
  turn=self.session.scene.s['budgets'][i]['turn'];step=p['step']
  try:r=self.cmd('combat_move',id=i,path=[step],turn=turn)
  except ValueError:
   self.pending={'kind':'master_decision','actor':i,'proposal':p,'reason':'passo rifiutato dal PEE'};return deepcopy(self.pending)
  if r['reaction_pending']:self.pending={'kind':'reaction','actor':i,'step':step,'turn':turn,'windows':r['master_proposals']}
  elif r['master_proposals']:self.pending={'kind':'master_decision','actor':i,'consequences':r['master_proposals']}
  return {'kind':'movement','result':r}
 def resolve(self,decision,receipt,spent=()):
  if not self.pending or not receipt.strip():raise ValueError('risoluzione Master richiesta')
  p=self.pending;i=p['actor']
  if p['kind']=='reaction':
   if decision not in ('resume','cancel'):raise ValueError('decisione')
   if not set(spent)<={w['reactor'] for w in p['windows']}:raise ValueError('reazione estranea')
   for j in spent:
    f=self.session.scene.s['combat_ext']['facts'][j];self.cmd('combat_facts',id=j,reach_m=f['reach_m'],hostile_to=f['hostile_to'],reaction_available=False,incapacitated=f['incapacitated'],sees=f['sees'])
   self.cmd('reaction_resolve',actor=i,decision=decision,receipt=receipt)
   if decision=='resume':
    r=self.cmd('combat_move',id=i,path=[p['step']],turn=p['turn'])
    if r['reaction_pending']:self.pending=dict(p,windows=r['master_proposals']);return r
    if r['master_proposals']:self.pending={'kind':'master_decision','actor':i,'consequences':r['master_proposals']};return r
   else:r={'cancelled':True}
  else:
   if decision!='acknowledge':raise ValueError('decisione Master esplicita necessaria')
   r={'acknowledged':True};self.action_done=True
  self.pending=None;return r
 def end(self):
  if self.pending or not self.started:raise ValueError('turno incompleto')
  self.started=False;self.action_done=False;self.cursor+=1
  if self.cursor==len(self.roster):self.cursor=0;self.round_id+=1
 def public_view(self,**kwargs):
  self.look(self.hero_id);v=project(self.session,self.hero_id,self.scene_id,master=True,**kwargs);self.previous=v;return v
 def save(self,path):
  data={'schema':1,'hero_id':self.hero_id,'scene_id':self.scene_id,'snapshot':self.session.snapshot(master=True),'roster':self.roster,'memory':{i:asdict(m) for i,m in self.memory.items()},'cursor':self.cursor,'round_id':self.round_id,'pending':self.pending,'serial':self.serial,'previous':self.previous,'started':self.started,'action_done':self.action_done}
  path=Path(path);fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.g3-')
  try:
   with os.fdopen(fd,'w') as f:json.dump(data,f,ensure_ascii=False);f.flush();os.fsync(f.fileno())
   os.replace(tmp,path)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
 @classmethod
 def load(cls,path):
  d=json.loads(Path(path).read_text());assert d.pop('schema')==1
  return cls(CombatSession.restore(d.pop('snapshot'),master=True),**d)
