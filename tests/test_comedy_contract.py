"""Offline textual checks of optional comedy direction; not a conversational playtest."""
import json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
class ComedyContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core=(ROOT/'core/CORE.md').read_text(encoding='utf-8')
        cls.section=cls.core.split('**REGIA COMICA — CONTRASTO, EQUIVOCO E RIVELAZIONE.**',1)[1].split('\n\n',1)[0]
        cls.toolbox=(ROOT/'library/MASTER-CRAFT-TOOLBOX.md').read_text(encoding='utf-8').split('## Regia comica selettiva',1)[1]
    def contains(self, text, *parts):
        for part in parts:
            with self.subTest(part=part): self.assertIn(part,text)
    def test_single_transversal_contract(self):
        self.assertEqual(self.core.count('**REGIA COMICA — CONTRASTO, EQUIVOCO E RIVELAZIONE.**'),1)
        self.contains(self.section,'Solo post-gate','tono e preferenze','senza registro comico')
    def test_interruption_and_agency(self):
        self.contains(self.section,'frase interrotta','completamento plausibile','lascia aperta la reazione','Non completare le frasi del PG','nessun esito automatico')
    def test_perception_consent_and_payoff(self):
        self.contains(self.section,'tappi auricolari','annuire non equivale a consenso','stabilita prima della rivelazione, mai retrodatata','informazioni acquisite plausibilmente','intervento competente')
    def test_toolbox_examples(self):
        self.contains(self.toolbox,'Parola interrotta e reinterpretazione','Equivoco percettivo e rivelazione differita','Richiamo e conseguenze','fonte indipendente stabilita','non obbliga il gruppo','dopo una ripresa')
    def test_optional_tone_and_fast_live(self):
        self.contains(self.section,'Nessuna gag obbligatoria','accessibilità, gravità e ritmo','In MASTER proponi possibilità condizionali','in FAST LIVE mantieni il budget esistente','senza nuove letture obbligatorie')
    def test_no_preload(self):
        m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text(encoding='utf-8'))
        self.assertEqual(m['pre_gate'],['BOOTSTRAP.md'])
        self.assertEqual(m['fast_live_narrative'],['BOOTSTRAP.md'])
        self.assertNotIn('library/MASTER-CRAFT-TOOLBOX.md',m['post_gate_order'])
if __name__=='__main__':unittest.main()
