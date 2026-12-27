import unittest, tempfile, shutil
from pathlib import Path
from library.route_preflight import check_route
from library.rules_lookup import lookup
ROOT=Path(__file__).resolve().parents[1]
class RoutePreflight(unittest.TestCase):
    def run_route(self,p,mode='play',**kw):
        return check_route(p,edition=kw.pop('edition',lookup(p,root=ROOT)['edition']),requested_mode=mode,root=kw.pop('root',ROOT),**kw)
    def test_explicit_dnd(self): self.assertEqual(self.run_route('dnd_2014',scope_confirmed=True)['status'],'CONSISTENT')
    def test_edition_never_converts(self):
        r=self.run_route('dnd_2014',edition='D&D 2024 / SRD 5.2.1',scope_confirmed=True)
        self.assertEqual((r['profile'],r['reason']),('dnd_2014','edition'))
    def test_mork_no_autonomous_play(self): self.assertEqual(self.run_route('mork-borg',scope_confirmed=True)['status'],'STOP')
    def test_mork_needs_conditions(self): self.assertEqual(self.run_route('mork-borg','assist',scope_confirmed=True)['reason'],'conditions')
    def test_mork_hosted(self): self.assertEqual(self.run_route('mork-borg','assist',scope_confirmed=True,conditions_confirmed=True)['status'],'CONSISTENT')
    def test_conditional_requires_confirmation(self): self.assertEqual(self.run_route('brancalonia-5e2014',scope_confirmed=True)['reason'],'conditions')
    def test_conditional_confirmed(self): self.assertEqual(self.run_route('brancalonia-5e2014',scope_confirmed=True,conditions_confirmed=True)['status'],'CONSISTENT')
    def test_nc_missing(self): self.assertEqual(self.run_route('not-the-end',scope_confirmed=True)['reason'],'noncommercial')
    def test_nc_confirmed(self): self.assertEqual(self.run_route('not-the-end',scope_confirmed=True,noncommercial_confirmed=True)['status'],'CONSISTENT')
    def test_unknown_does_not_fallback(self):
        with self.assertRaises(ValueError): check_route('eberron',edition='Eberron',requested_mode='play',root=ROOT)
    def test_scope_false(self): self.assertEqual(self.run_route('dnd_2024')['reason'],'scope')
    def test_boolean_strict(self):
        with self.assertRaises(ValueError): self.run_route('dnd_2014',scope_confirmed='yes')
    def test_original_separate(self): self.assertEqual(self.run_route('tattica-eroica',scope_confirmed=True)['profile'],'tattica-eroica')
    def test_invalid_mode(self):
        with self.assertRaises(ValueError): self.run_route('dnd_2014','random')
    def test_registry_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            r=Path(td)
            for p in ['library/RULES-INDEX.json','library/RUNTIME-MANIFEST.json','SYSTEM-SUPPORT.md','SYSTEM-QUICKSTARTS.md','adapters/mork-borg/ADAPTER.md','adapters/mork-borg/QUICKSTART.md']:
                (r/p).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/p,r/p)
            p=r/'SYSTEM-SUPPORT.md';p.write_text(p.read_text().replace('MÖRK BORG / core inglese 2019, senza classe','MÖRK BORG / altra edizione'))
            with self.assertRaises(ValueError):self.run_route('mork-borg','assist',root=r,scope_confirmed=True,conditions_confirmed=True)
    def test_no_preload(self):
        import json
        m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text());self.assertNotIn('library/route_preflight.py',m['pre_gate']+m['fast_live_narrative']+m['post_gate_order'])
