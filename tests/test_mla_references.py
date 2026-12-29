"""Structural regression of the optional reference catalogue (no network calls)."""
import json
from pathlib import Path
import re
import unittest
ROOT = Path(__file__).resolve().parents[1]

class ReferenceContract(unittest.TestCase):
    def test_each_profile_has_reference_file(self):
        adapters = [p for p in (ROOT / 'adapters').iterdir() if (p / 'ADAPTER.md').is_file()]
        self.assertTrue(adapters)
        for p in adapters:
            with self.subTest(profile=p.name):
                self.assertTrue((p / 'REFERENCES.md').is_file())
                self.assertTrue((p / 'SOURCES.md').is_file())
    def test_reference_trigger_contract(self):
        for p in (ROOT / 'adapters').glob('*/REFERENCES.md'):
            with self.subTest(profile=p.parent.name):
                txt = p.read_text(encoding='utf-8')
                if p.parent.name == 'dh-srd20':
                    import hashlib
                    self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), '2d1e54581505d85e7b445efa66e7f6af2b1a11788728946ae310636f3699eae9')
                    self.assertIn('solo per approfondimenti espliciti o contestazioni pertinenti', txt)
                    self.assertIn('nessun caricamento automatico durante l’avvio', txt)
                    self.assertIn('non implicano affiliazione o autorizzazione al riuso dei contenuti', txt)
                else:
                    self.assertIn('approfondimento esplicito o contestazione pertinente', txt)
                    self.assertIn('mai caricare automaticamente', txt)
                    self.assertIn('Un link non conferisce diritti', txt)
                links = re.findall(r'\]\((https://[^)]+)\)', txt)
                self.assertEqual(len(links), len(set(links)))
    def test_no_reference_preload(self):
        m = json.loads((ROOT / 'library/RUNTIME-MANIFEST.json').read_text())
        paths = m['pre_gate'] + m['post_gate_order'] + m['fast_live_narrative'] + list(m['sha256'])
        self.assertFalse(any('REFERENCES.md' in p for p in paths))
        self.assertNotIn('library/GENRE-CRAFT.md', paths)
    def test_genre_craft_only_optional(self):
        text = (ROOT / 'library/GENRE-CRAFT.md').read_text()
        self.assertIn('Non caricare automaticamente', text)
        self.assertIn('dopo il gate', text)
        self.assertIn('non è un adapter', text)
        self.assertIn('[Regia per generi](GENRE-CRAFT.md)', (ROOT / 'library/ADVENTURE-TOOLS.md').read_text())

if __name__ == '__main__':
    unittest.main()
