"""Private opt-in exact checkpoint cache. Full replay on a miss. Trusted Master only.
Canonical snapshots remain the source of truth. No PEE monkeypatch or pickle.
"""
from pathlib import Path
import sys, os, json, hashlib, hmac, tempfile, secrets
P=Path(__file__).resolve().parent; ROOT=P.parent
from master_support import CombatSession, SceneCombat
from pee.session_authority import strict_json,digest
MAX_BYTES=64*1024*1024

def atomic(path,data):
    path=Path(path);fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.verified-')
    try:
        with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def local_key(path):
    path=Path(path)
    try:fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    except FileExistsError:pass
    else:
        with os.fdopen(fd,'wb') as f:f.write(secrets.token_bytes(32));f.flush();os.fsync(f.fileno())
    if path.is_symlink() or path.stat().st_mode & 0o077:raise ValueError('chiave non privata')
    k=path.read_bytes()
    if len(k)!=32:raise ValueError('chiave non valida')
    return k

def fingerprint():
    h=hashlib.sha256();base=P.parents[1]/'pee_v04d/pee'
    for p in sorted(base.rglob('*.py'))+[Path(__file__)]:
        h.update(p.name.encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
    h.update(sys.version.encode());return h.hexdigest()

def pack(x):
    if type(x) is dict:return ['d',[[pack(k),pack(v)] for k,v in x.items()]]
    if type(x) is tuple:return ['t',[pack(v) for v in x]]
    if type(x) is list:return ['l',[pack(v) for v in x]]
    if x is None or type(x) in (str,int,float,bool):return ['v',x]
    raise ValueError('tipo non supportato: '+str(type(x)))

def unpack(x):
    t,v=x
    if t=='d':return {unpack(k):unpack(z) for k,z in v}
    if t=='t':return tuple(map(unpack,v))
    if t=='l':return list(map(unpack,v))
    if t=='v' and (v is None or type(v) in (str,int,float,bool)):return v
    raise ValueError('formato cache')

def seal_live(s,cache,key):
    """Trusted Master only: s must be the live session obtained from verified restore or replay.
    Caller must not mutate private fields. Not an authentication boundary for arbitrary objects."""
    if type(s) is not CombatSession:raise ValueError('classe sessione')
    snapshot=s.snapshot(master=True)
    payload={'schema':1,'fingerprint':fingerprint(),'snapshot_sha256':digest(snapshot),
             'scene':pack(vars(s.scene)),'authority':pack({k:v for k,v in vars(s).items() if k!='scene'})}
    data=json.dumps(payload,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    if len(data)>MAX_BYTES:raise ValueError('budget cache')
    atomic(cache,hmac.digest(key,data,'sha256')+data)
    return snapshot

def prepare(snapshot,cache,key):
    s=CombatSession.restore(snapshot,master=True)
    if s.snapshot(master=True)!=snapshot:raise ValueError('snapshot non canonico')
    seal_live(s,cache,key)
    return s

def restore(snapshot,cache,key):
    path=Path(cache)
    try:
        if path.stat().st_size>MAX_BYTES+32:raise ValueError('budget cache')
        raw=path.read_bytes();tag,data=raw[:32],raw[32:]
        if not hmac.compare_digest(tag,hmac.digest(key,data,'sha256')):raise ValueError('firma cache')
        r=strict_json(data.decode())
        if r['schema']!=1 or r['fingerprint']!=fingerprint() or r['snapshot_sha256']!=digest(snapshot):raise ValueError('cache obsoleta')
        a=unpack(r['authority']);b=unpack(r['scene'])
        s=CombatSession.__new__(CombatSession);s.__dict__.update(a)
        s.scene=SceneCombat(**b['config']);s.scene.__dict__.update(b)
        s._verify_authority()
        if s.snapshot(master=True)!=snapshot:raise ValueError('snapshot cache incoerente')
        return s,True
    except (OSError,ValueError,TypeError,KeyError,AttributeError,RecursionError):
        return prepare(snapshot,cache,key),False
