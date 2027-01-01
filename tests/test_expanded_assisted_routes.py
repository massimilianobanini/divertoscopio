"""Offline trial verification; does not establish legal clearance, RAW or actual play."""
from pathlib import Path
import unittest,json,re
from library.route_preflight import check_route, VARIANTS
from library.rules_lookup import lookup
ROOT=Path(__file__).resolve().parents[1]
NEW={'wanderhome', 'ronin', 'vaesen-2020', 'fate-of-cthulhu', 'nobi-nobi-thriller-en', 'root-rpg', 'bluebeards-bride', 'lovecraftesque-1e', 'vampiri-v5', 'wfrp4', 'troika', 'mythic-gme-2e', 'cthulhu-confidential', 'heart-core', 'cryptid-creeks-2024', 'brindlewood-bay-short', 'everyone-is-john-2002', 'fabula-ultima', 'star-wars-ffg', 'critical-sanctuary-en', 'dragonbane', 'household-2e', 'wildsea-basic-2023', 'dolmenwood', 'hunter-h5', 'end-of-the-world-ffg', 'spire-core', 'non-cedere-al-sonno-2006', 'ryuutama-en', 'imperium-maledictum-2023', 'shadowdark', 'breathless-2e', 'ars-magica-5e-standard', 'pathfinder-2e-remaster', 'broken-compass-2020', 'werewolf-w5', 'city-of-mist-original', 'wilderfeast-qs14', 'wrath-glory-2020', 'cowboy-bebop-quickstart', 'pokerole-2e', 'green-oaks-2022', 'dark-heresy2e', 'one-ring-2e'}
OLD={'numenera', '7th-sea-2e', 'dnd_2024', 'ten-candles', 'dread-tower', 'cyberpunk-red', 'l5r-5e-2018', 'daggerheart_srd20', 'dungeonslayers-35', 'fiasco-classic', 'avventura-pulp-esplosiva', 'pasion-de-las-pasiones-quickstart', 'passione-e-tradimenti', 'yellow-king-rpg', 'teens-in-space-2019', 'dnd_2014', 'lex-arcana', 'four-against-darkness', 'symbaroum-original', 'brancalonia-5e2014', 'kids-on-bikes-1e', 'blades-in-the-dark', 'sine-requie', 'alice-is-missing-2020', 'not-the-end', 'call-of-cthulhu-7e', 'tattica-eroica', 'kids-on-brooms-2020', 'mork-borg', 'mausritter', 'swade', 'dungeonslayers-4', 'draw-steel'}
class ExpandedRoutes(unittest.TestCase):
    def test_exact_profiles_and_no_duplicate_alias(self):
        rows=[l.split('|')[1:6] for l in (ROOT/'SYSTEM-SUPPORT.md').read_text().splitlines() if '[ADAPTER.md](adapters/' in l and l.startswith('| ')]
        self.assertEqual({r[0].strip() for r in rows},NEW|OLD)
        self.assertEqual(len(rows),len(NEW|OLD))
        aliases={}
        for id,ed,aa,mode,path in rows:
            for alias in aa.strip().split(';'):
                key=alias.strip().casefold()
                if key in aliases:self.assertEqual(aliases[key],id.strip())
                aliases[key]=id.strip()
    def test_uniform_public_confidence_without_new_routes(self):
        support=(ROOT/'SYSTEM-SUPPORT.md').read_text(encoding='utf-8')
        rows=re.findall(r'^\| ([\w-]+) \| (65%|85%|NON VALUTATO) \|',support,re.M)
        self.assertEqual(len(rows),len(NEW|OLD))
        self.assertEqual({id for id,value in rows},NEW|OLD)
        self.assertTrue(all(value=='65%' for id,value in rows))
        self.assertIn('Nessun valore per sistemi non pubblicati',support)
        self.assertIn("Per l'overlay Family & Mixed Age vale il sistema base",support)
    def test_every_new_profile_assisted_only(self):
        for id in NEW:
            with self.subTest(id=id):
                e=lookup(id,root=ROOT)['edition']
                self.assertEqual(check_route(id,edition=e,requested_mode='play',scope_confirmed=True,conditions_confirmed=True,root=ROOT)['status'],'STOP')
                self.assertEqual(check_route(id,edition=e,requested_mode='assist',scope_confirmed=True,conditions_confirmed=False,root=ROOT)['reason'],'conditions')
                self.assertEqual(check_route(id,edition=e,requested_mode='assist',scope_confirmed=False,conditions_confirmed=True,root=ROOT)['reason'],'scope')
                extra={'variant':VARIANTS[id][0]} if id in VARIANTS else ({'host_profile':'dnd_2014'} if id=='mythic-gme-2e' else {})
                self.assertEqual(check_route(id,edition=e,requested_mode='assist',scope_confirmed=True,conditions_confirmed=True,root=ROOT,**extra)['status'],'CONSISTENT')
                self.assertEqual(check_route(id,edition='different',requested_mode='assist',scope_confirmed=True,conditions_confirmed=True,root=ROOT)['reason'],'edition')
    def test_sources_and_notices_and_no_confidence_claim(self):
        support=(ROOT/'SYSTEM-SUPPORT.md').read_text()
        for id in NEW:
            with self.subTest(id=id):
                p=ROOT/'adapters'/id
                self.assertIn(f'| {id} | 65% |',support)
                for name in ('ADAPTER.md','QUICKSTART.md','CULTURAL-REFERENCES.md','SOURCES.md','NOTICE.md','REFERENCES.md'):
                    self.assertTrue((p/name).is_file())
                    self.assertNotRegex((p/name).read_text(),r'https://(?:drive|docs)\.google\.com/|/mnt/data/|PRIVATO\.zip')
                self.assertFalse(any(p.glob('*.py')))
    def test_scoped_help_is_not_blocked_by_play_mode(self):
        idx=json.loads((ROOT/'library/RULES-INDEX.json').read_text())
        affected=0
        for p in idx['profiles']:
            if p['id'] not in NEW: continue
            q=(ROOT/p['quickstart']['path']).read_text()
            self.assertNotIn('Il tavolo conferma la regola e i risultati effettivi nei limiti consentiti.',q)
            self.assertIn('Completa direttamente le singole operazioni verificate e lecite',q)
            self.assertIn('Restano i limiti specifici del profilo',q)
            affected+=1
        self.assertEqual(affected,44)
        for path, phrase in [('core/CORE.md','Assistenza per singola operazione'),('library/RULES-LOOKUP.md','Operazione prima dell’etichetta'),('library/INDEPENDENT-ASSISTANCE.md','Capacità disponibili per operazione'),('SYSTEM-SUPPORT.md','Lo STOP sul PLAY autonomo non è un divieto generale')]:
            self.assertIn(phrase,(ROOT/path).read_text())
        swade=(ROOT/'adapters/swade/ADAPTER.md').read_text()
        self.assertIn('Non inserire, chiedere, caricare, riassumere, elaborare o ricostruire',swade)
        self.assertIn('senza arbitraggio RAW',swade)
    def test_settings_are_not_rulesets(self):
        for id in ('eberron','journey-to-ragnarok'):
            with self.assertRaises(ValueError):lookup(id,root=ROOT)
        for name in ('EBERRON.md','JOURNEY-TO-RAGNAROK.md'):
            self.assertTrue((ROOT/'library/settings'/name).is_file())
        self.assertIn('D&D 2014',(ROOT/'adapters/brancalonia-5e2014/GASTROCOMICHE-CRAFT.md').read_text())
    def test_no_new_preload(self):
        m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text())
        self.assertEqual(m['pre_gate'],['BOOTSTRAP.md'])
        self.assertEqual(m['fast_live_narrative'],['BOOTSTRAP.md'])
        self.assertFalse(any(id in p for id in NEW for p in m['post_gate_order']))
        for id in NEW:self.assertNotIn(id,(ROOT/'BOOTSTRAP.md').read_text())
