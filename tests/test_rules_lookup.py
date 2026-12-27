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
        entries=idx['profiles'];self.assertEqual(rows,[(p['id'],p['edition'],p['mode'],p['path']) for p in entries]);self.assertEqual(set(r[0] for r in rows),{'dnd_2024', 'bluebeards-bride', 'lovecraftesque-1e', 'troika', 'wfrp4', 'heart-core', 'critical-sanctuary-en', 'hunter-h5', 'dolmenwood', 'avventura-pulp-esplosiva', 'pasion-de-las-pasiones-quickstart', 'brancalonia-5e2014', 'blades-in-the-dark', 'mork-borg', 'wilderfeast-qs14', 'dungeonslayers-4', 'green-oaks-2022', 'dark-heresy2e', 'one-ring-2e', 'wanderhome', 'numenera', 'vaesen-2020', 'nobi-nobi-thriller-en', 'l5r-5e-2018', 'cryptid-creeks-2024', 'teens-in-space-2019', 'spire-core', 'sine-requie', 'alice-is-missing-2020', 'not-the-end', 'shadowdark', 'kids-on-brooms-2020', 'werewolf-w5', 'city-of-mist-original', 'draw-steel', 'ronin', 'fate-of-cthulhu', 'cyberpunk-red', 'daggerheart_srd20', 'dragonbane', 'fiasco-classic', 'lex-arcana', 'kids-on-bikes-1e', 'imperium-maledictum-2023', 'breathless-2e', 'broken-compass-2020', 'wrath-glory-2020', 'mausritter', 'cowboy-bebop-quickstart', 'pokerole-2e', '7th-sea-2e', 'root-rpg', 'ten-candles', 'vampiri-v5', 'mythic-gme-2e', 'cthulhu-confidential', 'dread-tower', 'brindlewood-bay-short', 'dungeonslayers-35', 'everyone-is-john-2002', 'fabula-ultima', 'star-wars-ffg', 'household-2e', 'wildsea-basic-2023', 'passione-e-tradimenti', 'yellow-king-rpg', 'end-of-the-world-ffg', 'dnd_2014', 'non-cedere-al-sonno-2006', 'four-against-darkness', 'symbaroum-original', 'tattica-eroica', 'ryuutama-en', 'call-of-cthulhu-7e', 'ars-magica-5e-standard', 'pathfinder-2e-remaster', 'swade'})
        for p in entries:
            with self.subTest(p=p['id']):
                self.assertEqual(hashlib.sha256((ROOT/p['path']).read_bytes()).hexdigest(),p['sha256']);self.assertTrue((ROOT/p['notice']).is_file())
    def test_source_metadata_not_overstated(self):
        idx=json.loads((ROOT/'library/RULES-INDEX.json').read_text());known={p['id']:p['source_metadata'] for p in idx['profiles'] if p['source_metadata'] is not None};self.assertEqual(set(known),{'dnd_2014','dnd_2024','daggerheart_srd20','everyone-is-john-2002'});self.assertEqual(known['dnd_2014']['version'],'SRD 5.1');self.assertEqual(known['dnd_2024']['version'],'SRD 5.2.1');self.assertEqual(known['daggerheart_srd20']['license'],'DPCGL 2.0')
    def test_no_preload(self):
        b=(ROOT/'BOOTSTRAP.md').read_text();self.assertNotIn('RULES-INDEX.json',b);self.assertNotIn('record_roll',b);self.assertNotIn('math_lab.py',b)
if __name__=='__main__':unittest.main()
