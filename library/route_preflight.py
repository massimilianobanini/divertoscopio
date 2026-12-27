"""Optional offline post-gate consistency check. Not a router, licence oracle or RNG."""
from pathlib import Path
import re, json, hashlib
from library.rules_lookup import lookup, _index
ROOT=Path(__file__).resolve().parents[1]
# Canonical exact choices; do not infer them from an ambiguous family name.
VARIANTS={
    'star-wars-ffg': ('edge-of-the-empire','age-of-rebellion','force-and-destiny'),
    'green-oaks-2022': ('briscola','super-tombola'),
    'fabula-ultima': ('it-1.4','en-1.1'),
    'ronin': ('bare-bones','core-2024'),
}


def _exact_file(root, relative, max_bytes=200_000):
    p=root/relative
    if not p.is_relative_to(root) or p.resolve()!=p or not p.is_file() or p.stat().st_size>max_bytes:
        raise ValueError('Percorso di controllo non valido')
    return p.read_bytes()


def _registry(root):
    manifest=json.loads(_exact_file(root,'library/RUNTIME-MANIFEST.json'))
    if manifest.get('format')!='DIV-RUNTIME-MANIFEST-1': raise ValueError('Manifest incompatibile')
    hashes=manifest.get('sha256',{})
    for rel in ('SYSTEM-SUPPORT.md','SYSTEM-QUICKSTARTS.md','library/RULES-INDEX.json'):
        if hashlib.sha256(_exact_file(root,rel)).hexdigest()!=hashes.get(rel):
            raise ValueError('Registro e manifest divergenti')


def check_route(profile, *, edition, requested_mode, scope_confirmed=False,
                conditions_confirmed=False, noncommercial_confirmed=False, variant=None, host_profile=None, root=ROOT):
    """Check only the selected ID. Never search another route or mutate state.
    Caller supplies actual context; booleans are not proof of rights/consent.
    """
    root=Path(root).resolve()
    if requested_mode not in ('play','assist'):
        raise ValueError('Modalità non riconosciuta')
    for flag in (scope_confirmed,conditions_confirmed,noncommercial_confirmed):
        if type(flag) is not bool: raise ValueError('Condizione non valida')
    _registry(root)
    meta=lookup(profile,root=root)
    out={'profile':profile,'edition':meta['edition'],'mode':requested_mode,
         'status':'REVIEW_REQUIRED','reason':'scope'}
    if edition!=meta['edition']:
        return dict(out,reason='edition')
    # SYSTEM-SUPPORT.md remains authoritative. The index must agree with it.
    rows=[m.groups() for line in (root/'SYSTEM-SUPPORT.md').read_text(encoding='utf-8').splitlines()
          if (m:=re.fullmatch(r'\| ([\w-]+) \| (.*?) \| (.*?) \| ([A-Z_]+) \| \[ADAPTER.md\]\((adapters/[^)]+)\) \|',line)) and m[1]==profile]
    if len(rows)!=1 or (rows[0][1],rows[0][3],rows[0][4])!=(meta['edition'],meta['mode'],meta['path']):
        raise ValueError('Registro canonico e indice divergenti')
    qpath=str(Path(meta['path']).with_name('QUICKSTART.md').as_posix())
    qrows=[m[1] for line in (root/'SYSTEM-QUICKSTARTS.md').read_text(encoding='utf-8').splitlines()
           if (m:=re.fullmatch(r'\| \[.*?\]\('+re.escape(qpath)+r'\) \| .*? \| (play|assist|conditional) \|',line))]
    qmeta=_index(root)[profile].get('quickstart')
    if len(qrows)!=1 or not isinstance(qmeta,dict) or qmeta.get('path')!=qpath or qmeta.get('mode')!=qrows[0] or hashlib.sha256(_exact_file(root,qpath)).hexdigest()!=qmeta.get('sha256'):
        raise ValueError('Quickstart non univoco o incoerente')
    if not scope_confirmed: return out
    if meta['mode']=='NC_SA' and not noncommercial_confirmed:
        return dict(out,reason='noncommercial')
    if qrows[0]=='assist' and requested_mode=='play':
        return dict(out,status='STOP',reason='assisted_only')
    if (qrows[0] in ('assist','conditional') or requested_mode=='assist') and not conditions_confirmed:
        return dict(out,reason='conditions')
    if profile in VARIANTS:
        if type(variant) is not str or variant not in VARIANTS[profile]:
            return dict(out,reason='variant')
        out['variant']=variant
    elif variant is not None:
        return dict(out,reason='unexpected_variant')
    if profile=='mythic-gme-2e':
        # Only check identity; do not switch or load the host's adapter.
        if type(host_profile) is not str or host_profile==profile or host_profile not in _index(root):
            return dict(out,reason='host')
        out['host_profile']=host_profile
    elif host_profile is not None:
        return dict(out,reason='unexpected_host')
    return dict(out,status='CONSISTENT',reason='declared_scope_only')

SETTING_GUIDES={
    'eberron': ('library/settings/EBERRON.md', {'dnd_2014':('2014',), 'dnd_2024':('2024',)}),
    'journey-to-ragnarok': ('library/settings/JOURNEY-TO-RAGNAROK.md', {'dnd_2014':('core-2018','quickstart-it-2017')}),
    'brancalonia': ('adapters/brancalonia-5e2014/GASTROCOMICHE-CRAFT.md', {'brancalonia-5e2014':('2014',)}),
}


def review_setting(setting, *, profile, edition, version, intent, gate_passed=False,
                   scope_confirmed=False, root=ROOT):
    """Check a guide only after explicit play/preparation intent; never a new route or state change.
    Caller attests gate and scope. No licence, authenticity or actual-play guarantee.
    """
    if type(gate_passed) is not bool or type(scope_confirmed) is not bool:
        raise ValueError('Condizione non valida')
    if intent not in ('play','prepare','reference','ordinary'):
        raise ValueError('Intento non valido')
    out={'status':'NO_LOAD','reason':'gate_or_intent','route_selected':False,'applied':False}
    if not gate_passed or not scope_confirmed or intent not in ('play','prepare'):
        return out
    if type(setting) is not str or setting not in SETTING_GUIDES:
        return dict(out,status='REVIEW_REQUIRED',reason='setting')
    rel,bases=SETTING_GUIDES[setting]
    if type(profile) is not str or profile not in bases:
        return dict(out,status='REVIEW_REQUIRED',reason='base')
    if type(version) is not str or version not in bases[profile]:
        return dict(out,status='REVIEW_REQUIRED',reason='version')
    root=Path(root).resolve()
    _registry(root)
    meta=lookup(profile,root=root)
    if edition!=meta['edition']:
        return dict(out,status='REVIEW_REQUIRED',reason='edition')
    item=json.loads(_exact_file(root,'library/RULES-INDEX.json')).get('setting_guides',{}).get(setting)
    if not isinstance(item,dict) or item.get('path')!=rel or hashlib.sha256(_exact_file(root,rel)).hexdigest()!=item.get('sha256'):
        raise ValueError('Guida di ambientazione incoerente')
    return dict(out,status='FOUND',reason='declared_scope_only',path=rel,profile=profile,edition=edition,version=version)
