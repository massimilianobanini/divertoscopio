"""Offline dependency inventory; do not load in PLAY. Regenerate deliberately after changing files."""
from pathlib import Path
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'library/RUNTIME-MANIFEST.json'
CHAIN=['RUNTIME-HOTFIX-V0.3.2-BASE.md','RUNTIME-HOTFIX-V0.3.3.md','RUNTIME-HOTFIX-V0.3.4.md','RUNTIME-HOTFIX-V0.3.5.md','RUNTIME-HOTFIX-V0.3.6.md','RUNTIME-V0.4-CANDIDATE.md','V0.4-CANDIDATE.md']
PATHS=['BOOTSTRAP.md','START-HERE.md','RUNTIME-HOTFIX-V0.3.2.md','core/CORE.md','player/PLAYER.md','master/MASTER.md','SYSTEM-SUPPORT.md','SYSTEM-QUICKSTARTS.md','protocols/PROTOCOLS.md',*CHAIN,'protocols/CHASE.md','modules/INTEGRITA.md','modules/integrita/engine.py','modules/integrita/vault.py','modules/integrita/random_draw.py','modules/integrita/narrative_draw.py','modules/integrita/checkpoint.py','adapters/blades-in-the-dark/MECHANICS.json','fast-master/TOOLS/memory_view.py','design-lab/CORE.md','library/RULES-INDEX.json','library/RULES-LOOKUP.md','library/rules_lookup.py','library/sheet_check.py','design-lab/MATH-LAB/SPEC.md','design-lab/TOOLS/math_lab.py','design-lab/TOOLS/project_io.py','design-lab/TOOLS/creative_tools.py']
def build():
    router=(ROOT/'RUNTIME-HOTFIX-V0.3.2.md').read_text();positions=[router.index(f'{i+1}. `{p}`') for i,p in enumerate(CHAIN)]
    if positions!=sorted(positions):raise ValueError('Ordine router incompatibile')
    return {'format':'DIV-RUNTIME-MANIFEST-1','scope':'QA offline; no preload, no new runtime authority','pre_gate':['BOOTSTRAP.md'],'fast_live_narrative':['BOOTSTRAP.md'],'post_gate_order':CHAIN,'sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in PATHS}}
def verify():
    if json.loads(MANIFEST.read_text())!=build():raise ValueError('Manifest incoerente; verificare precedenze, contenuto e versione prima di rigenerare')
if __name__=='__main__':
    if sys.argv[1:]==['--regenerate']:MANIFEST.write_text(json.dumps(build(),ensure_ascii=False,indent=2)+'\n')
    elif not sys.argv[1:]:verify();print('Manifest runtime: OK')
    else:raise SystemExit('Uso: check_runtime_manifest.py [--regenerate]')
