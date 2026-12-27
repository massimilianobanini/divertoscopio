"""Static launch regression guard; byte budget is not a ChatGPT latency benchmark."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASELINE_BYTES = 26948  # Public commit 6b8baa5693580e81f12679d8c78f9c0f41da0f41.


class BootstrapBudget(unittest.TestCase):
    def test_pre_gate_budget(self):
        manifest = json.loads((ROOT / 'library/RUNTIME-MANIFEST.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['pre_gate'], ['BOOTSTRAP.md'])
        self.assertEqual(manifest['fast_live_narrative'], ['BOOTSTRAP.md'])
        self.assertLessEqual((ROOT / 'BOOTSTRAP.md').stat().st_size, BASELINE_BYTES)

    def test_quickstart_contract_is_single_source(self):
        boot = (ROOT / 'BOOTSTRAP.md').read_text(encoding='utf-8')
        self.assertEqual(boot.count('P0 — accesso rapido, senza domande duplicate.'), 1)
        self.assertIn('Precedenza P0:', boot)
        self.assertIn('zero nuove chiamate a tool o file', boot)
        self.assertIn('SISTEMA DELEGATO — P0', boot)
