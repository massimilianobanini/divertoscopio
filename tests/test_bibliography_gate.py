"""Offline integrity checks, not browsing, legal clearance or actual play."""
import hashlib,json,shutil,tempfile,unittest,re
from pathlib import Path
from unittest.mock import patch
from library.rules_lookup import lookup, lookup_bibliography
ROOT=Path(__file__).resolve().parents[1]
ROWS=json.loads((ROOT/'library/RULES-INDEX.json').read_text())['profiles']
NEW=[r for r in ROWS if r.get('review')=='scoped assistance; no autonomous RAW claim']

class BibliographyGate(unittest.TestCase):
    def request(self,r,**kw):
        return lookup_bibliography(r['id'],trigger=kw.pop('trigger','deep_dive'),expected_edition=kw.pop('expected_edition',r['edition']),scope_confirmed=kw.pop('scope_confirmed',True),**kw)
    def test_explicit_triggers_for_all_profiles(self):
        self.assertEqual(len(ROWS),77)
        for r in ROWS:
            for trigger in ('deep_dive','claim'):
                with self.subTest(id=r['id'],trigger=trigger):
                    out=self.request(r,trigger=trigger);self.assertEqual(out['status'],'FOUND');self.assertEqual(out['bibliography']['path'],str(Path(r['path']).with_name('REFERENCES.md')));self.assertFalse(out['external_access']);self.assertFalse(out['content_returned']);self.assertNotIn('content',out)
    def test_ordinary_flow_rejected_without_reads(self):
        with patch.object(Path,'read_bytes',side_effect=AssertionError('unexpected read')):
            for trigger in ('fast_boot','play','raw','fast_master_live','resume','character_creation','',None):
                with self.subTest(trigger=trigger),self.assertRaises(ValueError):self.request(ROWS[0],trigger=trigger)
    def test_metadata_lookup_does_not_load_references(self):
        orig=Path.read_bytes
        def read(p):
            if p.name=='REFERENCES.md':raise AssertionError('unexpected REFERENCES read')
            return orig(p)
        with patch.object(Path,'read_bytes',read):
            for r in ROWS:
                with self.subTest(id=r['id']):self.assertEqual(lookup(r['id'])['edition'],r['edition'])
    def test_scope_and_edition(self):
        for r in ROWS:
            with self.subTest(id=r['id']):
                with self.assertRaises(ValueError):self.request(r,scope_confirmed=False)
                with self.assertRaises(ValueError):self.request(r,expected_edition='other')
    def test_identification_not_licence_metadata(self):
        self.assertEqual(len(NEW),44)
        for r in NEW:
            with self.subTest(id=r['id']):
                d=ROOT/Path(r['path']).parent
                self.assertRegex((d/'REFERENCES.md').read_text(),r'https://[^\s)>]+')
                self.assertNotRegex((d/'NOTICE.md').read_text(),r'\b(?:Gate P0|audit P0|dossier|bozza|payload)\b')
                if r['id']!='everyone-is-john-2002':self.assertIsNone(r['source_metadata'])
    def test_tamper_cross_profile_and_symlink(self):
        r=next(r for r in NEW if r['id']=='heart-core');target=next(r for r in NEW if r['id']=='spire-core')
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);(base/'library').mkdir();p=base/'library/RULES-INDEX.json';shutil.copy2(ROOT/'library/RULES-INDEX.json',p)
            for row in (r,target):
                for name in ('ADAPTER.md','REFERENCES.md'):
                    q=Path(row['path']).with_name(name);(base/q).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/q,base/q)
            q=base/r['bibliography']['path'];raw=q.read_bytes();self.assertEqual(self.request(r,root=base)['status'],'FOUND')
            q.write_bytes(raw+b'\nchanged');
            with self.assertRaises(ValueError):self.request(r,root=base)
            q.write_bytes(raw);idx=json.loads(p.read_text());row=next(a for a in idx['profiles'] if a['id']==r['id']);row['bibliography']=target['bibliography'];p.write_text(json.dumps(idx))
            with self.assertRaises(ValueError):self.request(r,root=base)
            shutil.copy2(ROOT/'library/RULES-INDEX.json',p);q.unlink();q.symlink_to(base/target['bibliography']['path'])
            with self.assertRaises(ValueError):self.request(r,root=base)
    def test_no_new_preload(self):
        m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text());self.assertEqual(m['pre_gate'],['BOOTSTRAP.md']);self.assertFalse(any('REFERENCES.md' in p for p in m['post_gate_order']))
