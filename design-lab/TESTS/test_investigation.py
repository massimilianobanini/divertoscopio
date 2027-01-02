import pathlib, sys, unittest, copy
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'design-lab'/'TOOLS'))
import playtest as t
import rule_engine as r
from test_rule_engine import fixture, op, ref

class Investigation(unittest.TestCase):
    def model(self, eligible, extra=False):
        p,_=fixture()
        fields={'conclusion':{'min':0,'max':3,'initial':0},'route':{'min':0,'max':1,'initial':0}}
        actions={f'accuse_{i}':{'rule':'a','inputs':{},'guards':[op('eq',ref('state.conclusion'),0),op('eq',int(i in eligible),1)],'effects':[{'field':'conclusion','expr':i}]} for i in range(1,4)}
        if extra:
            actions['alternate']={'rule':'a','inputs':{},'guards':[op('eq',ref('state.conclusion'),0),op('eq',ref('state.route'),0)],'effects':[{'field':'route','expr':1}]}
        return r.install(p,{'format':'DL-RULES-1','approved_sha256':r.decision_hash(p),'fields':fields,'derived':[],'actions':actions},consent=True)
    def audit(self, eligible, extra=False, **kw):
        q=self.model(eligible,extra); before=copy.deepcopy(q)
        out=t.audit(q,terminal=[{'id':'resolved','expr':op('gt',ref('state.conclusion'),0)}],invariants=[],identity_field='conclusion',identities=[1,2,3],**kw)
        self.assertEqual(q,before)
        return out
    def test_unique(self): self.assertEqual(self.audit([2])['investigation']['status'],'unique')
    def test_ambiguous(self): self.assertEqual(self.audit([1,3])['investigation']['observed_identities'],[1,3]); self.assertEqual(self.audit([1,3])['investigation']['status'],'ambiguous')
    def test_none(self): self.assertEqual(self.audit([])['investigation']['status'],'none')
    def test_partial(self): self.assertEqual(self.audit([1,3],max_states=2)['investigation']['status'],'incomplete')
    def test_distinct_identities_not_terminal_states(self):
        out=self.audit([2],extra=True);self.assertEqual(out['outcomes']['terminal-states'],2);self.assertEqual(out['investigation']['status'],'unique')
    def test_undeclared_identity(self):
        out=t.audit(self.model([2]),terminal=[{'id':'resolved','expr':op('gt',ref('state.conclusion'),0)}],invariants=[],identity_field='conclusion',identities=[1,3]);self.assertEqual(out['investigation']['status'],'incomplete')

    def test_all_subsets_against_independent_oracle(self):
        for mask in range(8):
            eligible=[i for i in range(1,4) if mask & (1 << (i-1))]
            with self.subTest(eligible=eligible):
                out=self.audit(eligible,extra=True)['investigation']
                self.assertEqual(out['observed_identities'],eligible)
                self.assertEqual(out['status'],['none','unique','ambiguous','ambiguous'][len(eligible)])
                self.assertTrue(out['complete_within_formal_model'])

    def test_depth_and_attempt_budget_prevent_verdict(self):
        for limits in ({'depth':0},{'max_attempts':1}):
            with self.subTest(limits=limits):
                self.assertEqual(self.audit([1,3],**limits)['investigation']['status'],'incomplete')

    def test_invalid_invariant_prevents_verdict(self):
        out=t.audit(self.model([2]),terminal=[{'id':'resolved','expr':op('gt',ref('state.conclusion'),0)}],invariants=[{'id':'bad','expr':2}],identity_field='conclusion',identities=[1,2,3])
        self.assertEqual(out['investigation']['status'],'incomplete')

    def test_violated_invariant_prevents_verdict(self):
        out=t.audit(self.model([2]),terminal=[{'id':'resolved','expr':op('gt',ref('state.conclusion'),0)}],invariants=[{'id':'not_two','expr':op('lt',ref('state.conclusion'),2)}],identity_field='conclusion',identities=[1,2,3])
        self.assertEqual(out['investigation']['status'],'incomplete')

    def test_duplicate_and_boolean_candidate_rejected(self):
        for ids in ([1,1],[True,2],[],[4]):
            with self.subTest(ids=ids),self.assertRaises(r.Invalid):
                t.audit(self.model([2]),terminal=[{'id':'resolved','expr':op('gt',ref('state.conclusion'),0)}],invariants=[],identity_field='conclusion',identities=ids)
