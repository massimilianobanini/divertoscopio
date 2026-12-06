"""Private candidate: narrow reaction refresh to actual potentially eligible reactors.
No change to the PEE, authoritative commands, or renderer. Observation scheduling differs
intentionally from G3: inactive NPCs do not get free observations at every allied step.
"""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parent
from controller import Controller as Baseline, deepcopy, propose

class Controller(Baseline):
    def cmd(self,op,**kw):
        # G3's resolve() updates reaction availability via combat_facts. Preserve
        # optional Master-authorized rule flags instead of reverting to defaults.
        if op=='combat_facts':
            old=self.session.scene.s.get('combat_ext',{}).get('facts',{}).get(kw['id'],{})
            for k,src in [('allies','allies'),('reaction_on_exit','reaction_on_exit'),('reaction_on_enter','reaction_on_enter'),('heading_deg','heading')]:
                if src in old:kw.setdefault(k,old[src])
        return super().cmd(op,**kw)
    def facts(self,i,reset=False):
        v=self.look(i);state=self.session.scene.s
        old=state.get('combat_ext',{}).get('facts',{}).get(i,{})
        spec={'reach':old['reach_m'],'hostile':old['hostile_to']} if old else self.roster.get(i,{'reach':1.5,'hostile':list(self.roster) if i==self.hero_id else []})
        names=[a['label'] for a in state['actors'].values()]
        if len(names)!=len(set(names)):raise ValueError('etichette ambigue')
        labels={a['label'] for a in v['actors'] if a['visibility'] not in ('memory','owned')}
        self.cmd('combat_facts',id=i,reach_m=spec['reach'],hostile_to=spec['hostile'],reaction_available=reset or old.get('reaction_available',False),incapacitated=old.get('incapacitated',False),sees={j:state['actors'][j]['label'] in labels for j in spec['hostile']},allies=old.get('allies',[]),reaction_on_exit=old.get('reaction_on_exit',state.get('combat_ext',{}).get('profile',{}).get('ruleset') in ('dnd2014','dnd2024')),reaction_on_enter=old.get('reaction_on_enter',False),heading_deg=old.get('heading',0))
    def execute(self,request):
        if self.pending or not self.started or self.action_done or request['actor']!=self.actor or request['revision']!=self.session.revision:raise ValueError('proposta obsoleta o turno non attivo')
        i=self.actor;v=self.session.player_output(i,'view',master=True);m=deepcopy(self.memory[i]);p=propose(v,self.target_label(i),m,self.roster[i]['patrol'])
        if request['proposal']!=p:raise ValueError('proposta alterata')
        # Never skip a possible reactor, including actors outside the scheduled roster.
        # Refresh before a move, using roster policy for scheduled actors and preserved facts otherwise.
        if p['action']=='move':
            fs=self.session.scene.s.get('combat_ext',{}).get('facts',{})
            for j,f in list(fs.items()):
                hostile=f['hostile_to']
                if j!=i and i in hostile and f['reaction_available'] and not f['incapacitated']:
                    self.facts(j)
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
