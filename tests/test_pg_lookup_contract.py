"""Static and synthetic tests of the post-gate character-preparation contract; not actual play."""
import json, unittest
from pathlib import Path
from library.sheet_check import check, complete_determined
from library.rules_lookup import lookup
ROOT=Path(__file__).resolve().parents[1]

def read(name): return (ROOT/name).read_text(encoding='utf-8')

class PGRecoveryContract(unittest.TestCase):
    def test_unknown_system_creation_contract(self):
        c=read('core/CORE.md')
        for marker in ('UNKNOWN SYSTEM DISCOVERY — creazione PG post-gate','Il registro locale non è una whitelist delle fonti','requisiti numerici e non numerici','non sostituirla con il minimo da quickstart','non implica consenso ai dadi'):
            self.assertIn(marker,c)
    def test_player_recovery_before_question(self):
        p=read('player/PLAYER.md')
        self.assertIn('tenta prima il recupero autonomo mirato consentito',p)
        self.assertIn('soltanto dopo una lacuna residua chiedi',p)
        self.assertIn('solo se manca e non è già delegato',p)
        self.assertEqual(p.count('altrimenti applica Unknown System Discovery di CORE 9'),2)
    def test_unavailable_adapter_fallback(self):
        t=read('START-HERE.md')
        self.assertIn('tenta il recupero pubblico mirato consentito',t)
        self.assertIn('cerca autonomamente le fonti pubbliche consentite',t)
        self.assertIn('non chiedere regole già accertabili',t)
    def test_default_public_recovery(self):
        self.assertIn('UNIVERSALE permette questo recupero senza cambio di livello',read('AFFIDABILITA-E-MIGLIORAMENTO.md'))
    def test_quickstart_recovery(self):
        self.assertIn('tentare prima il recupero autonomo mirato consentito',read('SYSTEM-QUICKSTARTS.md'))
    def test_unknown_is_not_local_index_requirement(self):
        self.assertIn('senza forzare una route o chiamare l’indice con un ID inesistente',read('library/RULES-LOOKUP.md'))
        with self.assertRaises(ValueError): lookup('synthetic-unregistered-test')
        ident={'system':'synthetic-unregistered-test','edition':'test-1'}
        sheet={**ident,'values':{'a':2,'b':None}}
        contract={**ident,'required':['a','b'],'checks':[{'id':'sum','basis':'TABLE_CONFIRMED','ref':'synthetic fixture','terms':{'a':1,'b':1},'min':5,'max':5}]}
        r=complete_determined(sheet,contract,expected_system=ident['system'],expected_edition=ident['edition'],authorized=True)
        self.assertEqual(r['proposed']['b']['value'],3);self.assertEqual(r['proposed']['b']['provenance'][0]['id'],'sum');self.assertIsNone(sheet['values']['b'])
        checked=check({**ident,'values':{'a':2,'b':3}},contract,expected_system=ident['system'],expected_edition=ident['edition'],authorized=True)
        self.assertEqual(checked['status'],'CONSISTENT_WITH_INPUT')
    def test_specific_restrictions_preserved(self):
        self.assertIn('Non inserire, chiedere, caricare, riassumere, elaborare o ricostruire contenuti di pubblicazioni Pinnacle',read('adapters/swade/ADAPTER.md'))
        self.assertIn('Un divieto applicabile non viene aggirato',read('library/RULES-LOOKUP.md'))
    def test_no_preload(self):
        manifest=json.loads(read('library/RUNTIME-MANIFEST.json'))
        self.assertEqual(manifest['pre_gate'],['BOOTSTRAP.md']);self.assertEqual(manifest['fast_live_narrative'],['BOOTSTRAP.md'])
        self.assertIn('I flag di perimetro e condizioni sono attestazioni del chiamante',read('library/RULES-LOOKUP.md'))
