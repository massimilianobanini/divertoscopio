"""Offline structural checks; not a model or RAW accuracy benchmark."""
import re
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MARK = "TUTOR-QUICKSTART-P0"
def read(path):
    return (ROOT / path).read_text(encoding="utf-8")
class QuickstartTeaching(unittest.TestCase):
    def test_routes_have_teaching_hooks(self):
        support = read("SYSTEM-SUPPORT.md")
        paths = set(re.findall(r"\]\((adapters/[^/)]+/ADAPTER\.md)\)", support))
        self.assertGreaterEqual(len(paths), 34)
        for path in paths:
            with self.subTest(path=path):
                self.assertIn(MARK, read(path))
        for path in (ROOT / "adapters").glob("*/ADAPTER.md"):
            self.assertIn(MARK, path.read_text(encoding="utf-8"), str(path))
    def test_shared_contract(self):
        for path in ("core/CORE.md", "player/PLAYER.md", "START-HERE.md", "SYSTEM-QUICKSTARTS.md", "SYSTEM-SUPPORT.md", "RUNTIME-HOTFIX-V0.3.2.md"):
            self.assertIn(MARK, read(path), path)
        self.assertNotIn(MARK, read("BOOTSTRAP.md"))
    def test_7th_sea_resolution(self):
        s = read("adapters/7th-sea-2e/ADAPTER.md")
        for term in ("Rischio singolo", "Sequenza d'Azione", "Sequenza Drammatica", "Quirk", "Hubris", "Virtù", "Punti Eroe", "Pericolo", "acquisto", "cambio di approccio", "Bruti", "manovre"):
            self.assertIn(term, s)
        for path in ("adapters/7th-sea-2e/PROCEDURE.md", "adapters/7th-sea-2e/QUICKSTART.md"):
            self.assertIn(MARK, read(path))
    def test_regression_status(self):
        s = read("tests/QUICKSTART-TEACHING-REGRESSION.md")
        self.assertIn("NOT_RUN", s)
        self.assertEqual(len(re.findall(r"\| Q\d{2} \|", s)), 18)
if __name__ == "__main__":
    unittest.main()
