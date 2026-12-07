import hashlib,json,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class RulesLookup(unittest.TestCase):
    def test_exact_routing_and_hashes(self):
        rows=[]
        for l in (ROOT/'SYSTEM-SUPPORT.md').read_text().splitlines():
            m=re.match(r'\| ([\w-]+) \| (.*?) \| (.*?) \| ([A-Z_]+) \| \[ADAPTER.md\]\((adapters/[^)]+)\) \|',l)
            if m:
                i,e,_,mode,path=m.groups();rows.append((i,e,mode,path))
        idx=json.loads((ROOT/'library/RULES-INDEX.json').read_text())
        self.assertEqual(idx['format'],'DIV-RULES-INDEX-1')
        entries=idx['profiles'];self.assertEqual(rows,[(p['id'],p['edition'],p['mode'],p['path']) for p in entries]);self.assertEqual(len(set(r[0] for r in rows)),33)
        for p in entries:
            with self.subTest(p=p['id']):
                self.assertEqual(hashlib.sha256((ROOT/p['path']).read_bytes()).hexdigest(),p['sha256']);self.assertTrue((ROOT/p['notice']).is_file())
    def test_source_metadata_not_overstated(self):
        idx=json.loads((ROOT/'library/RULES-INDEX.json').read_text());known={p['id']:p['source_metadata'] for p in idx['profiles'] if p['source_metadata'] is not None};self.assertEqual(set(known),{'dnd_2014','dnd_2024','daggerheart_srd20'});self.assertEqual(known['dnd_2014']['version'],'SRD 5.1');self.assertEqual(known['dnd_2024']['version'],'SRD 5.2.1');self.assertEqual(known['daggerheart_srd20']['license'],'DPCGL 2.0')
    def test_no_preload(self):
        b=(ROOT/'BOOTSTRAP.md').read_text();self.assertNotIn('RULES-INDEX.json',b);self.assertNotIn('record_roll',b);self.assertNotIn('math_lab.py',b)
if __name__=='__main__':unittest.main()
