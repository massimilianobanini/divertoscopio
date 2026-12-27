"""Static checks for the scoped independent-assistance route; not legal certification."""
import json
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
class ScopedAssistance(unittest.TestCase):
    def test_route_identity_and_mode(self):
        rows = (ROOT / 'SYSTEM-SUPPORT.md').read_text().splitlines()
        found = [r for r in rows if r.startswith('| mork-borg |') and 'ADAPTER.md' in r]
        self.assertEqual(len(found), 1)
        self.assertIn('INDIPENDENTE_ASSISTITO', found[0])
        self.assertIn('core inglese 2019', found[0])
    def test_no_current_license_claim(self):
        for p in ['index.html','adapters/mork-borg/NOTICE.md','adapters/mork-borg/ADAPTER.md','ADAPTER-NOTICES.md']:
            with self.subTest(path=p):
                self.assertNotIn('It is published under the MÖRK BORG Third Party License', (ROOT/p).read_text())
    def test_rules_file_no_rule_catalogue(self):
        t=(ROOT/'adapters/mork-borg/RULES.md').read_text()
        self.assertIn('non contiene il regolamento', t)
        for fragment in ('DR12','d66','Omens iniziali','6d10'):
            self.assertNotIn(fragment,t)
    def test_original_name_preserved_and_alternatives_not_autoactivated(self):
        t=(ROOT/'adapters/mork-borg/ADAPTER.md').read_text()
        self.assertIn('non convertire scheda',t)
        self.assertIn('Nessun doppio profilo automaticamente selezionato',t)
        support=(ROOT/'SYSTEM-SUPPORT.md').read_text()
        index = json.loads((ROOT/'library/RULES-INDEX.json').read_text())
        public_routes = {row.split('|')[1].strip() for row in support.splitlines() if row.startswith('| ') and '[ADAPTER.md](adapters/' in row}
        self.assertEqual(public_routes, {'dnd_2024', 'bluebeards-bride', 'lovecraftesque-1e', 'troika', 'wfrp4', 'heart-core', 'critical-sanctuary-en', 'hunter-h5', 'dolmenwood', 'avventura-pulp-esplosiva', 'pasion-de-las-pasiones-quickstart', 'brancalonia-5e2014', 'blades-in-the-dark', 'mork-borg', 'wilderfeast-qs14', 'dungeonslayers-4', 'green-oaks-2022', 'dark-heresy2e', 'one-ring-2e', 'wanderhome', 'numenera', 'vaesen-2020', 'nobi-nobi-thriller-en', 'l5r-5e-2018', 'cryptid-creeks-2024', 'teens-in-space-2019', 'spire-core', 'sine-requie', 'alice-is-missing-2020', 'not-the-end', 'shadowdark', 'kids-on-brooms-2020', 'werewolf-w5', 'city-of-mist-original', 'draw-steel', 'ronin', 'fate-of-cthulhu', 'cyberpunk-red', 'daggerheart_srd20', 'dragonbane', 'fiasco-classic', 'lex-arcana', 'kids-on-bikes-1e', 'imperium-maledictum-2023', 'breathless-2e', 'broken-compass-2020', 'wrath-glory-2020', 'mausritter', 'cowboy-bebop-quickstart', 'pokerole-2e', '7th-sea-2e', 'root-rpg', 'ten-candles', 'vampiri-v5', 'mythic-gme-2e', 'cthulhu-confidential', 'dread-tower', 'brindlewood-bay-short', 'dungeonslayers-35', 'everyone-is-john-2002', 'fabula-ultima', 'star-wars-ffg', 'household-2e', 'wildsea-basic-2023', 'passione-e-tradimenti', 'yellow-king-rpg', 'end-of-the-world-ffg', 'dnd_2014', 'non-cedere-al-sonno-2006', 'four-against-darkness', 'symbaroum-original', 'tattica-eroica', 'ryuutama-en', 'call-of-cthulhu-7e', 'ars-magica-5e-standard', 'pathfinder-2e-remaster', 'swade'})
        self.assertEqual(public_routes, {item['id'] for item in index['profiles']})
    def test_quickstart_assistance_mode(self):
        row=next(x for x in (ROOT/'SYSTEM-QUICKSTARTS.md').read_text().splitlines() if 'adapters/mork-borg/QUICKSTART.md' in x)
        self.assertTrue(row.endswith('| assist |'))
