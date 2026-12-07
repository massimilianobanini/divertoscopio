"""Structural and deterministic checks, not a model or actual-play benchmark."""
import ast, copy, importlib, re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def read(name):
    return (ROOT / name).read_text(encoding='utf-8')

class TextFirst(unittest.TestCase):
    def test_retired_paths_absent(self):
        for path in ('modules/graphics3d', 'modules/pee', 'modules/pee_v04d', 'modules/PEE.md', '.github/workflows/graphics-budget.yml', 'tests/public_smoke.py'):
            self.assertFalse((ROOT/path).exists(), path)

    def test_no_live_references(self):
        bad = re.compile(r'graphics3d|\bPEE\b|pee_v04d|KEY_MOMENTS|ENHANCED_CINEMATIC|visualizzatore offline|viewer HTML|HTML offline',re.I)
        for p in ROOT.rglob('*'):
            if '.git' in p.parts or p.name == Path(__file__).name or p.suffix.lower() not in {'.md','.py','.js','.mjs','.json','.html','.yaml','.yml','.txt','.css'}: continue
            self.assertIsNone(bad.search(p.read_text(encoding='utf-8')), str(p.relative_to(ROOT)))

    def test_consistent_menu(self):
        menu = "**Per iniziare più velocemente**, giocheremo in modalità testuale. Se vuoi, puoi chiedermi un'immagine della scena in qualsiasi momento."
        for f in ('BOOTSTRAP.md','START-HERE.md','player/PLAYER.md'):
            self.assertEqual(read(f).count(menu),1,f)

    def test_explicit_image_route(self):
        for f in ('BOOTSTRAP.md','START-HERE.md','RUNTIME-HOTFIX-V0.3.2.md','RUNTIME-HOTFIX-V0.3.2-BASE.md','player/PLAYER.md'):
            s=read(f);self.assertIn('IMMAGINI-SU-RICHIESTA.md',s,f);self.assertIn('richiesta esplicita',s,f)
        self.assertIn('soltanto allora, senza riaprire il gate',read('BOOTSTRAP.md'))

    def test_image_contract(self):
        s=read('IMMAGINI-SU-RICHIESTA.md')
        for phrase in ('non consenso alla generazione','non generare immagini successive senza richiesta esplicita','Una sola immagine per richiesta','GENERATED MEDIA ≠ CANON','Niente spoiler','Fallback immediato','non consuma tempo narrativo','non inventare coordinate','Non sostituire una nuova illustrazione con una ricerca','Non bloccare la partita'):
            self.assertIn(phrase,s)

    def test_core_continuity(self):
        s=read('core/CORE.md')
        for phrase in ('un solo stato autorevole di scena','riprendila senza doppio consumo','6 secondi per round','Gli altri GDR seguono le proprie regole','non fanno avanzare il tempo','Conserva l’orologio','importa soltanto fatti verificati e autorizzati'):
            self.assertIn(phrase,s)

    def test_independent_components_present(self):
        for f in ('modules/integrita/engine.py','modules/EMP.md','fast-master/QUICK.md','fast-master/TOOLS/integration_view.py','design-lab/UX.md','adapters/5e-srd51/ADAPTER.md','adapters/5e-srd521/ADAPTER.md','protocols/CHASE.md','ULTRA-GARANZIA.md','ULTRA-GARANZIA-REGISTRO.md','LICENSE','index.html','landing.js'):
            self.assertTrue((ROOT/f).is_file(),f)
        self.assertGreaterEqual(len(list((ROOT/'adapters').glob('*/ADAPTER.md'))),34)

    def test_ci_has_no_graphics(self):
        s=read('.github/workflows/repository-stress.yml')
        for token in ('test_*.py','check-narrative-contract.mjs','modules/integrita','fast-master/TOOLS'):self.assertIn(token,s)
        for token in ('playwright','public_smoke','graphics3d','pee_v04d'):self.assertNotIn(token,s)

    def test_import_independent_utilities(self):
        sys.path.insert(0,str(ROOT/'fast-master/TOOLS'))
        try:
            for f in (ROOT/'fast-master/TOOLS').glob('*.py'):
                ast.parse(f.read_text());self.assertIsNotNone(importlib.import_module(f.stem))
        finally:sys.path.pop(0)

    def test_resume_textual_metadata(self):
        sys.path.insert(0,str(ROOT/'fast-master/TOOLS'))
        try:
            i=importlib.import_module('integration_view');m=importlib.import_module('memory_view')
            d=dict(campaign='c',session='s',system='original',edition='v1',profile='default',runtime='v05',domains={'core':dict(authority='core',revision='c1'),'spatial':dict(authority='core',revision='s1')},pending=False)
            before=copy.deepcopy(d)
            v=i.resume_gate(d,d,['core','spatial'],private_master=True)
            self.assertEqual(v['status'],'metadata-match');self.assertFalse(v['advance_authorized']);self.assertEqual(d,before)
            other=copy.deepcopy(d);other['domains']['spatial']['revision']='s2'
            self.assertEqual(i.resume_gate(d,other,['core','spatial'],private_master=True)['mismatch'],['spatial'])
            legacy=copy.deepcopy(d);legacy['domains']['pee']=legacy['domains'].pop('spatial')
            with self.assertRaises(m.Invalid):i.resume_gate(legacy,d,['core','spatial'],private_master=True)
        finally:sys.path.pop(0)

if __name__=='__main__':unittest.main()
