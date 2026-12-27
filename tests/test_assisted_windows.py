"""Synthetic offline checks of selected route guidance and existing Journal invariants.
No inference of RAW, licence, playtest or actual ChatGPT execution.
"""
import unittest,sys,tempfile,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'modules/integrita'))
from engine import Journal
from checkpoint import write_checkpoint,load_checkpoint
from library.rules_lookup import lookup
from library.route_preflight import check_route
PROFILES=('green-oaks-2022','fabula-ultima','dragonbane','vampiri-v5','broken-compass-2020','ryuutama-en','cryptid-creeks-2024','critical-sanctuary-en','cowboy-bebop-quickstart','nobi-nobi-thriller-en')
class AssistedWindows(unittest.TestCase):
 def journal(self,system):return Journal('trial',system,{'A':{'owner':'alice','label':'A','resources':{'pool':{'value':3,'max':3}}},'B':{'owner':'bob','label':'B','resources':{'pool':{'value':2,'max':2}}}},turn='A',clock=0,clock_unit='scene')
 def event(self,j,id,changes,actor='A',owner='alice'):
  return {'id':id,'base':j.revision,'kind':'action','actor':actor,'owner':owner,'reason':'synthetic confirmed choice','changes':changes}
 def test_selected_section(self):
  for p in PROFILES:
   with self.subTest(p=p):
    info=lookup(p,'Finestre e continuità specifiche',root=ROOT,scope_confirmed=True);self.assertEqual(info['status'],'FOUND');self.assertIn('non nuove regole RAW',info['content']);self.assertGreater(len(info['content']),400)
 def test_unconfirmed_scope(self):
  for p in PROFILES:
   with self.subTest(p=p),self.assertRaises(ValueError):lookup(p,'Finestre e continuità specifiche',root=ROOT)
 def test_play_remains_blocked(self):
  for p in PROFILES:
   with self.subTest(p=p):
    m=lookup(p,root=ROOT);self.assertEqual(check_route(p,edition=m['edition'],requested_mode='play',scope_confirmed=True,conditions_confirmed=True,root=ROOT)['status'],'STOP')
 def test_edition_separation(self):
  for p in PROFILES:
   with self.subTest(p=p):
    self.assertEqual(check_route(p,edition='different',requested_mode='assist',scope_confirmed=True,conditions_confirmed=True,root=ROOT)['reason'],'edition')
 def test_cost_and_retry_after_restore(self):
  for p in PROFILES:
   with self.subTest(p=p),tempfile.TemporaryDirectory() as d:
    j=self.journal(p);e=self.event(j,'one',[{'op':'resource','actor':'A','key':'pool','delta':-1}]);j.commit(e,authorized=True)
    m=lookup(p,root=ROOT);ctx={'campaign':'trial','system':p,'edition':m['edition'],'scene':'test','location':'test','fiction_time':'now','pending':{'action_id':'a2','phase':'decision','owner':'bob','decision':'confirm next step'},'notes':'synthetic'}
    rec=write_checkpoint(d,j.snapshot(),ctx,authorized=True);rest=load_checkpoint(d,rec['checkpoint_id'],authorized=True,expected_system=p,expected_edition=m['edition']);j=Journal.restore(rest['snapshot']);before=j.snapshot();self.assertTrue(j.commit(e,authorized=True)['duplicate']);self.assertEqual(j.snapshot(),before);self.assertEqual(rest['context']['pending']['owner'],'bob')
 def test_other_player_cost_not_authorized(self):
  for p in PROFILES:
   with self.subTest(p=p):
    j=self.journal(p);before=j.snapshot();e=self.event(j,'bad',[{'op':'resource','actor':'B','key':'pool','delta':-1}]);
    with self.assertRaises(ValueError):j.commit(e,authorized=True)
    self.assertEqual(j.snapshot(),before)
 def test_private_fact_not_shared(self):
  for p in PROFILES:
   with self.subTest(p=p):
    j=self.journal(p);j.commit(dict(self.event(j,'fact',[{'op':'fact','key':'private','text':'only A knows','audience':['alice']}]),kind='adjudication',actor=None,owner=None),authorized=True);self.assertIn('private',j.player_view('alice')['facts']);self.assertNotIn('private',j.player_view('bob')['facts'])
 def test_no_new_preload(self):
  m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text());self.assertEqual(m['pre_gate'],['BOOTSTRAP.md']);self.assertFalse(any(p in q for p in PROFILES for q in m['post_gate_order']))
