"""Synthetic continuity regression, using the existing Journal; not actual play."""
import json, tempfile, unittest, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'modules/integrita'))
from engine import Journal
from checkpoint import write_checkpoint, load_checkpoint

class SettingContinuity(unittest.TestCase):
    def setUp(self):
        self.j=Journal('c1','DND-2014',{'A':{'owner':'alice','label':'A','resources':{'supply':{'value':3,'max':3}}},'B':{'owner':'bob','label':'B','resources':{'supply':{'value':2,'max':2}}}},turn='A',clock=0,clock_unit='day')
    def ev(self,eid,changes,kind='adjudication',actor=None,owner=None):
        return {'id':eid,'base':self.j.revision,'kind':kind,'actor':actor,'owner':owner,'reason':'synthetic authorized outcome','changes':changes}
    def commit(self,event):return self.j.commit(event,authorized=True)
    def cost(self,actor,delta):return {'op':'resource','actor':actor,'key':'supply','delta':delta}
    def fact(self,key,text,audience):return {'op':'fact','key':key,'text':text,'audience':audience}
    def thread(self,status='ACTIVE',certainty='CANON'):
        return {'op':'thread','key':'pledge','value':{'text':'Return before dawn','audience':['alice'],'certainty':certainty,'status':status,'trigger':None,'due':2}}
    def context(self):return {'campaign':'c1','system':'DND-2014','edition':'2014','scene':'Crossing','location':'Ferry','fiction_time':'dawn','pending':{'action_id':'a1','phase':'decision','owner':'bob','decision':'choose crossing'},'notes':'fiction only'}
    def test_clock_due_does_not_execute(self):
        self.commit(self.ev('promise',[self.thread()])); self.commit(self.ev('travel',[{'op':'clock','value':2}]))
        before=self.j.snapshot();self.assertIn('pledge',self.j.due(authorized=True)['threads']);self.assertEqual(self.j.snapshot(),before);self.assertEqual(self.j.player_view('alice')['threads']['pledge']['status'],'ACTIVE')
    def test_clock_does_not_move_on_read(self):
        before=self.j.snapshot()
        for _ in range(100): self.j.player_view('alice');self.j.due(authorized=True)
        self.assertEqual(self.j.snapshot(),before)
    def test_group_cost_and_clock_atomic(self):
        before=self.j.snapshot();e=self.ev('travel',[self.cost('A',-1),{'op':'clock','value':1},self.cost('B',-3)])
        with self.assertRaises(ValueError):self.commit(e)
        self.assertEqual(self.j.snapshot(),before)
    def test_group_retry_after_checkpoint(self):
        e=self.ev('travel',[self.cost('A',-1),self.cost('B',-1),{'op':'clock','value':1}]);self.commit(e)
        with tempfile.TemporaryDirectory() as d:
            r=write_checkpoint(d,self.j.snapshot(),self.context(),authorized=True);rest=load_checkpoint(d,r['checkpoint_id'],authorized=True,expected_system='DND-2014',expected_edition='2014');self.j=Journal.restore(rest['snapshot']);before=self.j.snapshot();self.assertTrue(self.commit(e)['duplicate']);self.assertEqual(self.j.snapshot(),before);self.assertEqual(rest['context']['pending']['owner'],'bob')
    def test_edition_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            r=write_checkpoint(d,self.j.snapshot(),self.context(),authorized=True)
            with self.assertRaises(ValueError):load_checkpoint(d,r['checkpoint_id'],authorized=True,expected_edition='2024')
            with self.assertRaises(ValueError):load_checkpoint(d,r['checkpoint_id'],authorized=True,expected_system='DND-2024')
    def test_private_pledge_and_hidden_hypothesis(self):
        self.commit(self.ev('promise',[self.thread()]));other=self.j.player_view('bob')
        self.commit(self.ev('hypothesis',[{'op':'thread','key':'rumor','value':{'text':'Unverified suspicion','audience':['*'],'certainty':'CANDIDATE','status':'ACTIVE','trigger':None,'due':None}}]))
        self.assertNotIn('pledge',other['threads']);self.assertNotIn('rumor',self.j.player_view('alice')['threads']);self.assertEqual(other,self.j.player_view('bob'))
    def test_resolved_promise_not_reopened(self):
        self.commit(self.ev('promise',[self.thread()]));self.commit(self.ev('fulfilled',[self.thread('RESOLVED')]));before=self.j.snapshot()
        with self.assertRaises(ValueError):self.commit(self.ev('reopen',[self.thread()]))
        self.assertEqual(before,self.j.snapshot())
    def test_confirmed_roll_survives_intervening_event(self):
        a={'event_id':'roll1','roll_id':'result1','actor':'A','sides':20,'count':1,'source':'PLAYER_REPORTED','audience':['alice'],'base':self.j.revision,'results':[13],'authorized':True,'consent':True}
        r=self.j.record_roll(**a);choice=self.ev('choice',[self.cost('A',-1)],'action','A','alice');self.commit(self.ev('weather',[self.fact('wind','storm',['*'])]));before=self.j.snapshot()
        with self.assertRaises(ValueError):self.commit(choice)
        self.assertTrue(self.j.record_roll(**a)['duplicate']);self.assertEqual(self.j.snapshot(),before);self.assertEqual(r['roll']['results'],[13]);self.assertNotIn('result1',self.j.player_view('bob')['rolls'])
    def test_no_cross_owner_cost(self):
        before=self.j.snapshot()
        with self.assertRaises(ValueError):self.commit(self.ev('notconsented',[self.cost('B',-1)],'action','A','alice'))
        self.assertEqual(self.j.snapshot(),before)
    def test_no_new_route_or_setting_preload(self):
        m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text());paths=m['pre_gate']+m['post_gate_order']+m['fast_live_narrative']+list(m['sha256']);self.assertNotIn('library/SETTING-ASSISTANCE.md',paths)
        text=(ROOT/'SYSTEM-SUPPORT.md').read_text();self.assertFalse(any('Eberron' in l or 'Journey to Ragnarok' in l for l in text.splitlines() if l.startswith('|')))
        guide=(ROOT/'library/SETTING-ASSISTANCE.md').read_text();self.assertIn('non aggiunge una route',guide);self.assertIn('dopo il gate',guide)

if __name__=='__main__':unittest.main()
