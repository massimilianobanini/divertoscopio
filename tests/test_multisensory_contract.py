"""Offline textual checks of the narrative contract; no LLM or human playtest."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return (ROOT / path).read_text(encoding='utf-8')

class MultisensoryContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = read('core/CORE.md')
        cls.sens = cls.core.split('**REGIA MULTISENSORIALE.**', 1)[1].split('\n\n', 1)[0]

    def contains(self, text, *parts):
        for part in parts:
            with self.subTest(part=part):
                self.assertIn(part, text)

    def test_single_post_gate_contract(self):
        self.assertEqual(self.core.count('**REGIA MULTISENSORIALE.**'), 1)
        self.assertIn('Post-gate', self.core.split('**REGIA MULTISENSORIALE.**')[0].rsplit('\n\n', 2)[-2])

    def test_sensory_variety_not_quota(self):
        self.contains(self.sens, 'vista', 'udito', 'olfatto', 'tatto', 'gusto (solo se plausibile)', 'Nessuna quota per senso né lista obbligatoria')

    def test_embodied_cues_without_invented_mechanics(self):
        self.contains(self.sens, 'temperatura', 'equilibrio', 'movimento', 'propriocezione', 'vibrazioni', 'affanno', 'non inventare ostacoli, sintomi o effetti meccanici')

    def test_cue_classification(self):
        self.contains(self.sens, 'atmosfera, informazioni utilizzabili e indizi', 'non ogni dettaglio è un indizio')

    def test_perception_and_provenance(self):
        self.contains(self.sens, 'PG, distanza, luce, barriere, capacità, condizioni, PC_KNOWN e regole', 'non rivelare cause segrete né saltare prove necessarie')

    def test_agency(self):
        self.contains(self.sens, 'Non imporre emozioni, interpretazioni o azioni')

    def test_accessibility_and_pacing(self):
        self.contains(self.sens, 'accessibilità, preferenze, genere e urgenza', 'riduci o ometti descrizioni durante azioni rapide, dialoghi o chiarimenti')

    def test_continuity_single_state(self):
        self.contains(self.sens, 'cambiamento causale', 'solo stato autorevole già disponibile', 'solo delta materiali', 'non ripetere dettagli solo per varietà')

    def test_player_alignment(self):
        self.contains(read('player/PLAYER.md'), 'REGIA MULTISENSORIALE del CORE', 'capacità sensoriali diverse', 'non anticipare cause segrete', 'non tramite una prova aggirata', 'Nessuna descrizione aggiunta per forza')

    def test_master_alignment(self):
        self.contains(read('master/MASTER.md'), 'REGIA MULTISENSORIALE del CORE', 'cause riservate solo al destinatario autorizzato', 'i conteggi di dettagli sono indicativi, non minimi', 'Per una domanda diretta non aggiungere atmosfera')
        self.contains(self.sens, 'In MASTER le nuove idee restano proposte fino a conferma/uso')

    def test_fallback_alignment(self):
        s=read('START-HERE.md').split('## Fallback narrativo trasversale e inseguimenti — post-gate',1)[1].split('\n## ',1)[0]
        self.contains(s, 'Solo se CORE manca', 'REGIA MULTISENSORIALE minima', 'senza quote', 'non imporre reazioni', 'nessun dettaglio obbligatorio', 'Nessun nuovo menu o lettura pre-gate')

    def test_fast_master_budget(self):
        self.contains(read('fast-master/QUICK.md'), 'Mantieni Flash entro 30 parole quando sufficiente', 'niente minimi né nuove letture', 'distingui i fatti dalle proposte')
        self.contains(read('BOOTSTRAP.md'), 'Flash massimo 30 parole', '1–2 dettagli sensoriali')

    def test_no_preload(self):
        self.contains(self.sens, 'Nessuna nuova lettura, stato obbligatorio o menu')
        m=json.loads(read('library/RUNTIME-MANIFEST.json'))
        self.assertEqual(m['pre_gate'], ['BOOTSTRAP.md'])
        self.assertEqual(m['fast_live_narrative'], ['BOOTSTRAP.md'])

    def test_no_claim_of_observed_improvement(self):
        self.contains(read('KNOWN-LIMITATIONS.md'), 'regia multisensoriale è un contratto di istruzioni', 'restano da verificare in chat indipendenti e actual play', 'nessun aumento del divertimento è attestato')

if __name__ == '__main__':
    unittest.main()
