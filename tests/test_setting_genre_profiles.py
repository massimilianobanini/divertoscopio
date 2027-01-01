"""Static regression of optional genre profiles; not actual play."""
import re, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
GUIDE=ROOT/'library/SETTING-ASSISTANCE.md'
PROFILES=ROOT/'library/settings/genres'
EXPECTED=['fantasy-eroico', 'horror-gotico', 'sopravvivenza-arida', 'guerra-epica', 'multiverso', 'sandbox-sotterraneo', 'fantasy-corale', 'navigazione-cosmica', 'governo-successioni', 'mitologia-eroica', 'politica-urbana', 'accademia-magica', 'esplorazione-culturale', 'fantasy-tecnologico']

class GenreProfiles(unittest.TestCase):
    def test_exact_profiles(self):
        self.assertEqual(sorted(p.stem for p in PROFILES.glob('*.md')), sorted(EXPECTED))
    def test_links(self):
        links=re.findall(r'\(settings/genres/([a-z-]+)\.md\)', GUIDE.read_text(encoding='utf-8'))
        self.assertEqual(sorted(links), sorted(EXPECTED))
    def test_original_contract(self):
        for slug in EXPECTED:
            with self.subTest(slug=slug):
                t=(PROFILES/(slug+'.md')).read_text(encoding='utf-8')
                for token in ('Solo dopo il gate','non un adapter','mantieni sistema, edizione','Nessun modificatore implicito','non creare un registro parallelo','Non ricostruire il canone','FAST LIVE','## Riferimenti culturali','## Regia','## Esempio originale','Possibilità non esaustive','../../SETTING-ASSISTANCE.md'):
                    self.assertIn(token,t)
                self.assertNotIn('https://',t)
    def test_existing_contract(self):
        t=GUIDE.read_text(encoding='utf-8')
        for token in ('settings/EBERRON.md','settings/JOURNEY-TO-RAGNAROK.md','../adapters/brancalonia-5e2014/ADAPTER.md','non aggiunge una route','dopo il gate','non equivale a consenso a sostituirlo'):
            self.assertIn(token,t)
    def test_unique_examples(self):
        headings=[re.search(r'^## Esempio originale: (.+)$',(PROFILES/(s+'.md')).read_text(encoding='utf-8'),re.M).group(1) for s in EXPECTED]
        self.assertEqual(len(set(headings)),len(EXPECTED))

    def test_advanced_sections(self):
        headings=('## Repertorio avanzato — consultazione selettiva','### Cultural References — analogie operative','### Cultura materiale e quotidianità','### Società, istituzioni e voci','### Regia multisensoriale','### Scene alternative e conseguenze','### Anticliché e continuità')
        for slug in EXPECTED:
            with self.subTest(slug=slug):
                txt=(PROFILES/(slug+'.md')).read_text(encoding='utf-8')
                for h in headings: self.assertEqual(txt.count(h),1)
                self.assertIn('Quiete:',txt); self.assertIn('Pressione:',txt)
                self.assertIn('Nessuna quota',txt); self.assertIn('Non avanzare lo stato',txt)
                self.assertIn('senza letture aggiuntive',txt)
    def test_no_external_payload_in_genres(self):
        # Structural screening only, not legal clearance or output validation.
        for slug in EXPECTED:
            txt=(PROFILES/(slug+'.md')).read_text(encoding='utf-8')
            self.assertNotRegex(txt, r'(?i)https?://|!\[|<iframe\b|<img\b|sandbox:/')
    def test_no_manifest_or_route_activation(self):
        import json
        m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text(encoding='utf-8'))
        paths=m['pre_gate']+m['post_gate_order']+m['fast_live_narrative']+list(m['sha256'])
        self.assertFalse(any('settings/genres/' in p for p in paths))
        self.assertNotIn('library/SETTING-ASSISTANCE.md',paths)
        self.assertIn('non aggiungere letture',GUIDE.read_text(encoding='utf-8'))
    def test_distinct_advanced_scenes(self):
        scenes=[]
        for slug in EXPECTED:
            txt=(PROFILES/(slug+'.md')).read_text(encoding='utf-8')
            lines=txt.split('### Scene alternative e conseguenze\n',1)[1].split('### Anticliché',1)[0].strip()
            scenes.append(lines)
        self.assertEqual(len(set(scenes)),len(EXPECTED))

    def test_selective_read_contract(self):
        t=GUIDE.read_text(encoding='utf-8').split('## Repertori avanzati — uso facoltativo',1)[1]
        for phrase in ('zero nuove letture','apri un solo profilo pertinente','Non rileggere il profilo per ogni turno','senza presumere memoria o cache','mai caricare l\'intero repertorio'):
            self.assertIn(phrase,t)
    def test_lookup_and_live_independent(self):
        t=GUIDE.read_text(encoding='utf-8').split('## Repertori avanzati — uso facoltativo',1)[1]
        for phrase in ('In FAST LIVE semplice non aggiungere letture','lookup lecito necessario alle regole resta indipendente','senza fingere la consultazione','senza introdurre un secondo contratto multisensoriale'):
            self.assertIn(phrase,t)

    def test_forgotten_realms_italian_alias_contract(self):
        section=GUIDE.read_text(encoding='utf-8').split('## Denominazione italiana — Reami Dimenticati',1)[1].split('## Profili originali di genere',1)[0]
        for phrase in ('alias canonico già nel contesto di BOOTSTRAP', 'senza rilettura obbligatoria', 'settings/genres/fantasy-eroico.md', 'senza sostituire automaticamente', 'non cambiare sistema, edizione, stato', 'non dichiarare canone non verificato', 'Dopo il gate', 'Nessuna nuova route, domanda obbligatoria o lettura pre-gate', 'In FAST LIVE semplice non aggiungere letture'):
            self.assertIn(phrase,section)

    def test_alias_ingress_and_fallback_same_contract(self):
        boot=(ROOT/'BOOTSTRAP.md').read_text(encoding='utf-8')
        start=(ROOT/'START-HERE.md').read_text(encoding='utf-8')
        rule=next(l for l in boot.splitlines() if l.startswith('**Alias ambientazione:**'))
        self.assertEqual(boot.count('**Alias ambientazione:**'),1)
        self.assertEqual(start.count(rule),1)
        for s in ('«Reami Dimenticati» = «Forgotten Realms»','maiuscole e spazi superflui','IT: «Reami Dimenticati (Forgotten Realms)» alla prima menzione, poi «Reami Dimenticati»','EN: «Forgotten Realms»','salvo preferenza esplicita','Non cambiare sistema, edizione, campagna o stato','non sostituire il mondo richiesto'):
            self.assertIn(s,rule)
        self.assertIn('Se BOOTSTRAP non è disponibile nel contesto',start)
        self.assertLess(boot.index(rule),boot.index('## PASSO 1'))
    def test_core_selective_authority_no_double_read(self):
        core=(ROOT/'core/CORE.md').read_text(encoding='utf-8')
        self.assertIn('Se il contesto non basta, per una specializzazione narrativa parti da un solo profilo pertinente',core)
        self.assertIn('non leggere anche Regia originale se il profilo o il contesto bastano',core)
        self.assertIn('senza doppia consultazione automatica',core)
        self.assertIn('../library/ORIGINAL-GENRE-PLAY.md',core)

if __name__=='__main__': unittest.main()
