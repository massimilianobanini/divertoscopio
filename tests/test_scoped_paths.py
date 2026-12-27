"""Local path integrity; not a licence determination or live session."""
import json, tempfile, shutil, unittest, hashlib
from pathlib import Path
from library.rules_lookup import lookup, lookup_calculator, lookup_mechanics, lookup_generic_calculator
ROOT=Path(__file__).resolve().parents[1]
class ScopedPaths(unittest.TestCase):
    def fixture(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);r=Path(tmp.name)
        (r/'library').mkdir();shutil.copy2(ROOT/'library/RULES-INDEX.json',r/'library/RULES-INDEX.json')
        return r
    def row(self,p):
        return next(x for x in json.loads((ROOT/'library/RULES-INDEX.json').read_text())['profiles'] if x['id']==p)
    def copy(self,r,path):
        q=r/path;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/path,q);return q
    def swap(self,p):
        alias=p.with_name('identical-copy');shutil.copy2(p,alias);p.unlink();p.symlink_to(alias)
    def test_adapter_alias_rejected_even_same_hash(self):
        r=self.fixture();p=self.row('heart-core');f=self.copy(r,p['path']);self.assertEqual(lookup(p['id'],root=r)['edition'],p['edition']);self.swap(f)
        with self.assertRaises(ValueError):lookup(p['id'],root=r)
    def test_mechanics_alias_rejected_even_same_hash(self):
        r=self.fixture();p=self.row('blades-in-the-dark');self.copy(r,p['path']);f=self.copy(r,p['mechanics']['path']);self.swap(f)
        with self.assertRaises(ValueError):lookup_mechanics(p['id'],'score_obstacle',expected_edition=p['edition'],scope_confirmed=True,root=r)
    def test_six_calculators_and_notices_reject_alias(self):
        for p in json.loads((ROOT/'library/RULES-INDEX.json').read_text())['profiles']:
            if 'calculator' not in p:continue
            for key in ('path','notice'):
                with self.subTest(p=p['id'],key=key):
                    r=self.fixture();self.copy(r,p['path']);fs={k:self.copy(r,p['calculator'][k]) for k in ('path','notice')}
                    self.assertEqual(lookup_calculator(p['id'],expected_edition=p['edition'],scope_confirmed=True,root=r)['status'],'FOUND');self.swap(fs[key])
                    with self.assertRaises(ValueError):lookup_calculator(p['id'],expected_edition=p['edition'],scope_confirmed=True,root=r)
    def test_generic_no_route(self):
        got=lookup_generic_calculator('gumshoe-one-2-one',scope_confirmed=True)
        self.assertEqual(got['status'],'FOUND');self.assertFalse(got['route_selected']);self.assertFalse(got['applied']);self.assertFalse(got['roll_generated'])
        for name in ('cthulhu-confidential','yellow-king-rpg','other'):
            with self.assertRaises(ValueError):lookup_generic_calculator(name,scope_confirmed=True)
        with self.assertRaises(ValueError):lookup_generic_calculator('gumshoe-one-2-one')
    def test_generic_tamper_and_alias(self):
        for key in ('path','notice'):
            for method in ('alter','alias'):
                with self.subTest(key=key,method=method):
                    r=self.fixture();item=json.loads((ROOT/'library/RULES-INDEX.json').read_text())['generic_calculators']['gumshoe-one-2-one'];fs={k:self.copy(r,item[k]) for k in ('path','notice')};f=fs[key]
                    self.assertEqual(lookup_generic_calculator('gumshoe-one-2-one',scope_confirmed=True,root=r)['status'],'FOUND')
                    if method=='alter':f.write_bytes(f.read_bytes()+b'\n# altered')
                    else:self.swap(f)
                    with self.assertRaises(ValueError):lookup_generic_calculator('gumshoe-one-2-one',scope_confirmed=True,root=r)
    def test_targeted_source_limits_visible(self):
        ids=('pokerole-2e','bluebeards-bride','root-rpg','heart-core','spire-core','dolmenwood','cowboy-bebop-quickstart','star-wars-ffg','ronin')
        for k in ids:
            p=self.row(k);d=ROOT/Path(p['path']).parent
            self.assertIn('## Perimetro delle fonti',(d/'ADAPTER.md').read_text());self.assertIn('## Perimetro delle fonti',(d/'QUICKSTART.md').read_text());self.assertIn('## Condizione specifica',(d/'NOTICE.md').read_text());self.assertIn('## Condizione specifica',(d/'SOURCES.md').read_text())
