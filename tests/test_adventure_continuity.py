"""Synthetic integration cases using the existing Journal; not a rules or narration oracle."""
import sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'modules/integrita'))
from engine import Journal
from checkpoint import write_checkpoint, load_checkpoint

class AdventureContinuity(unittest.TestCase):
    def setUp(self):
        self.j=Journal('test-campaign','test-system',{
            'A':{'owner':'alice','label':'A','resources':{'food':{'value':2,'max':2}}},
            'B':{'owner':'bob','label':'B','resources':{'food':{'value':1,'max':1}}}},turn='A')
    def event(self,eid,changes,kind='adjudication',actor=None,owner=None):
        return {'id':eid,'base':self.j.revision,'kind':kind,'actor':actor,'owner':owner,'reason':'verified test outcome','changes':changes}
    def commit(self,e):return self.j.commit(e,authorized=True)
    def fact(self,key,text,audience):return {'op':'fact','key':key,'text':text,'audience':audience}
    def cost(self,a,delta):return {'op':'resource','actor':a,'key':'food','delta':delta}
    def test_consumption_retry_after_restore(self):
        e=self.event('meal',[self.cost('A',-1)],'action','A','alice');self.commit(e)
        self.j=Journal.restore(self.j.snapshot());self.assertTrue(self.commit(e)['duplicate'])
        self.assertEqual(self.j.player_view('alice')['actors']['A']['resources']['food']['value'],1)
    def test_independent_owners(self):
        old=self.j.snapshot()
        with self.assertRaises(ValueError):self.commit(self.event('unauth',[self.cost('B',-1)],'action','A','alice'))
        self.assertEqual(self.j.snapshot(),old)
    def test_multi_cost_atomic(self):
        old=self.j.snapshot()
        with self.assertRaises(ValueError):self.commit(self.event('travel',[self.cost('A',-1),self.cost('B',-2)]))
        self.assertEqual(old,self.j.snapshot())
    def test_private_identity(self):
        e=self.event('identity',[self.fact('identity','A uses a false name',['alice']),{'op':'knowledge','actor':'A','fact':'identity','known':True}]);self.commit(e)
        self.assertIn('identity',self.j.player_view('alice')['pc_known']['A']);self.assertNotIn('identity',self.j.player_view('bob')['facts'])
    def test_no_unpermitted_disclosure(self):
        self.commit(self.event('secret',[self.fact('identity','secret',['alice'])]));old=self.j.snapshot()
        with self.assertRaises(ValueError):self.commit(self.event('leak',[{'op':'knowledge','actor':'B','fact':'identity','known':True}]))
        self.assertEqual(self.j.snapshot(),old)
    def test_negative_fact_no_silent_overwrite(self):
        self.commit(self.event('collapse',[self.fact('bridge','destroyed',['*'])]));old=self.j.snapshot()
        with self.assertRaises(ValueError):self.commit(self.event('rewrite',[self.fact('bridge','intact',['*'])]))
        self.assertEqual(self.j.snapshot(),old)
    def test_explicit_correction(self):
        self.commit(self.event('collapse',[self.fact('bridge','destroyed',['*'])]));self.commit(self.event('repair',[self.fact('bridge','repaired',['*'])],'correction'))
        self.assertEqual(self.j.player_view('alice')['facts']['bridge'],'repaired')
    def test_pending_context_checkpoint(self):
        context={'campaign':'test-campaign','system':'test-system','edition':'test-edition','scene':'road','location':'bridge','fiction_time':'dawn','pending':{'action_id':'a1','phase':'decision','owner':'alice','decision':'choose verified precaution'},'notes':'second owner has not consented'}
        with tempfile.TemporaryDirectory() as d:
            r=write_checkpoint(d,self.j.snapshot(),context,authorized=True)
            restored=load_checkpoint(d,r['checkpoint_id'],authorized=True,expected_campaign='test-campaign',expected_edition='test-edition')
            self.assertEqual(restored['context'],context);self.assertEqual(restored['snapshot'],self.j.snapshot())
            with self.assertRaises(ValueError):load_checkpoint(d,r['checkpoint_id'],authorized=True,expected_edition='other')
    def test_stale_choice_requires_revalidation(self):
        e=self.event('choice',[self.cost('A',-1)],'action','A','alice');self.commit(self.event('intervening',[self.fact('weather','rain',['*'])]));old=self.j.snapshot()
        with self.assertRaises(ValueError):self.commit(e)
        self.assertEqual(self.j.snapshot(),old)

if __name__=='__main__':unittest.main()
