"""Offline routing and scoped guidance checks, not legal clearance or actual play."""
import unittest,json
from pathlib import Path
from library.route_preflight import check_route,VARIANTS
from library.rules_lookup import lookup
ROOT=Path(__file__).resolve().parents[1]
PROFILES=('city-of-mist-original', 'pokerole-2e', 'mythic-gme-2e', 'bluebeards-bride', 'spire-core', 'one-ring-2e', 'dolmenwood', 'end-of-the-world-ffg', 'vaesen-2020', 'wilderfeast-qs14', 'heart-core', 'brindlewood-bay-short', 'lovecraftesque-1e', 'wanderhome', 'household-2e', 'wfrp4', 'dark-heresy2e', 'wrath-glory-2020', 'imperium-maledictum-2023', 'shadowdark', 'root-rpg', 'non-cedere-al-sonno-2006', 'star-wars-ffg', 'ronin', 'hunter-h5', 'werewolf-w5', 'troika')
class VariantPreflight(unittest.TestCase):
 def route(self,p,**kw):
  return check_route(p,edition=lookup(p,root=ROOT)['edition'],requested_mode=kw.pop('requested_mode','assist'),scope_confirmed=True,conditions_confirmed=True,root=ROOT,**kw)
 def test_valid_variants(self):
  for p,variants in VARIANTS.items():
   for v in variants:
    with self.subTest(p=p,v=v):
     r=self.route(p,variant=v);self.assertEqual((r['status'],r['profile'],r['variant']),('CONSISTENT',p,v))
 def test_variant_required(self):
  for p in VARIANTS:
   for v in (None,'',[],True,'invalid'):
    with self.subTest(p=p,v=v):self.assertEqual(self.route(p,variant=v)['reason'],'variant')
 def test_cross_variant_rejected(self):
  for p in VARIANTS:
   for other,variants in VARIANTS.items():
    if other!=p:
     for v in variants:
      with self.subTest(p=p,v=v):self.assertEqual(self.route(p,variant=v)['reason'],'variant')
 def test_mythic_host_required(self):
  for h in (None,'','unknown','mythic-gme-2e',[],True):
   with self.subTest(h=h):self.assertEqual(self.route('mythic-gme-2e',host_profile=h)['reason'],'host')
 def test_mythic_host_stays_separate(self):
  for h in ('dnd_2014','dnd_2024','root-rpg','vampiri-v5'):
   with self.subTest(h=h):
    r=self.route('mythic-gme-2e',host_profile=h);self.assertEqual((r['status'],r['profile'],r['host_profile']),('CONSISTENT','mythic-gme-2e',h))
 def test_no_unrequested_auxiliary_or_variant(self):
  self.assertEqual(self.route('dnd_2014',host_profile='root-rpg')['reason'],'unexpected_host')
  self.assertEqual(self.route('root-rpg',variant='briscola')['reason'],'unexpected_variant')
 def test_play_still_blocked(self):
  for p,vs in VARIANTS.items():self.assertEqual(self.route(p,variant=vs[0],requested_mode='play')['status'],'STOP')
  self.assertEqual(self.route('mythic-gme-2e',host_profile='dnd_2014',requested_mode='play')['status'],'STOP')
 def test_scoped_guidance(self):
  for p in PROFILES:
   with self.subTest(p=p):
    r=lookup(p,'Continuità e decisioni specifiche',root=ROOT,scope_confirmed=True);self.assertEqual(r['status'],'FOUND');self.assertIn('non nuove regole RAW',r['content']);self.assertGreater(len(r['content']),300)
    with self.assertRaises(ValueError):lookup(p,'Continuità e decisioni specifiche',root=ROOT)
 def test_no_preload(self):
  m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text());self.assertEqual(m['pre_gate'],['BOOTSTRAP.md']);self.assertFalse(any(p in q for p in PROFILES for q in m['post_gate_order']))
