"""Static integration checks; not conversational playtest or legal opinion."""
import json, hashlib, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class OriginalGenrePlay(unittest.TestCase):
    def test_optional_guide(self):
        path='library/ORIGINAL-GENRE-PLAY.md';s=(ROOT/path).read_text();m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text())
        self.assertNotIn(path,m['sha256']); self.assertIn('../library/ORIGINAL-GENRE-PLAY.md',(ROOT/'core/CORE.md').read_text())
        for gate in ('pre_gate','fast_live_narrative','post_gate_order'):self.assertNotIn(path,m[gate])
        for title in ('Compagni e creature originali','Viaggi epici e speranza','Intrighi urbani e resistenza','Esplorazione perturbante e discesa'):self.assertIn('## '+title,s)
    def test_assisted_routes_unchanged(self):
        rows={r['id']:r for r in json.loads((ROOT/'library/RULES-INDEX.json').read_text())['profiles']};self.assertEqual(len(rows),77)
        for id in ('pokerole-2e','one-ring-2e','spire-core','heart-core'):
            r=rows[id];self.assertEqual(r['mode'],'INDIPENDENTE_ASSISTITO');self.assertEqual(r['quickstart']['mode'],'assist')
            for meta in (r,r['quickstart']):
                p=ROOT/meta['path'];self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),meta['sha256']);self.assertIn('../../library/ORIGINAL-GENRE-PLAY.md',p.read_text());self.assertIn('Non sostituire il gioco richiesto',p.read_text())
    def test_no_protected_catalogue_in_guide(self):
        s=(ROOT/'library/ORIGINAL-GENRE-PLAY.md').read_text().casefold()
        for word in ('charmander','pokédex','terra di mezzo','frodo','rowan rook','fallout table'):self.assertNotIn(word,s)
        for word in ('nessun catalogo derivato','scelta esplicita','nessun raw inventato'):self.assertIn(word,s)
