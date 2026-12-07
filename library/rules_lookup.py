"""Offline index verification and scoped heading retrieval. No network or rules inference."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]

def _index(root):
    p=root/'library/RULES-INDEX.json';data=json.loads(p.read_text(encoding='utf-8'))
    if data.get('format')!='DIV-RULES-INDEX-1' or not isinstance(data.get('profiles'),list):raise ValueError('Indice incompatibile')
    entries={}
    for r in data['profiles']:
        k=r['id'];path=r['path']
        if not isinstance(k,str) or k in entries or not isinstance(path,str) or not re.fullmatch(r'adapters/[a-z0-9-]+/ADAPTER\.md',path):raise ValueError('Route non valida')
        entries[k]=r
    return entries

def lookup(profile,heading=None,*,root=ROOT,scope_confirmed=False,noncommercial_confirmed=False):
    """Return verified metadata and optionally one matching Markdown section (not external manuals)."""
    root=Path(root).resolve();rows=_index(root)
    if type(profile) is not str or profile not in rows:raise ValueError('Profilo non riconosciuto; nessun fallback automatico')
    r=rows[profile];path=(root/r['path']).resolve()
    if not path.is_relative_to(root/'adapters'):raise ValueError('Percorso fuori repository')
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=r['sha256']:raise ValueError('Hash incoerente; non usare un adapter di altra versione')
    result={'profile':profile,'edition':r['edition'],'mode':r['mode'],'path':r['path'],'sha256':r['sha256'],'source_metadata':r.get('source_metadata'),'scope':'Solo adapter locale; non certificazione RAW o licenza.'}
    if heading is None:return result
    if scope_confirmed is not True:raise ValueError("Confermare il perimetro di fonte e modalità prima del recupero")
    if r['mode']=='NC_SA' and noncommercial_confirmed is not True:raise ValueError("Modulo NC: confermare uso non commerciale autorizzato")
    if not isinstance(heading,str) or not heading.strip() or len(heading)>160:raise ValueError('Titolo da cercare non valido')
    lines=raw.decode('utf-8').splitlines();heads=[];fenced=False
    for i,line in enumerate(lines):
        if line.lstrip().startswith('```') or line.lstrip().startswith('~~~'):fenced=not fenced;continue
        if fenced:continue
        m=re.match(r'^(#{1,6})\s+(.+?)\s*#*\s*$',line)
        if m:heads.append((i,len(m[1]),m[2].strip()))
    term=heading.strip().casefold();matches=[h for h in heads if term in h[2].casefold()];exact=[h for h in matches if h[2].casefold()==term];matches=exact or matches
    if len(matches)!=1:return {**result,'status':'AMBIGUOUS' if matches else 'NOT_FOUND','headings':[h[2] for h in matches[:20]],'count':len(matches)}
    start,level,title=matches[0];end=next((i for i,l,_ in heads if i>start and l<=level),len(lines));content='\n'.join(lines[start:end]);
    if len(content)>12000:return {**result,'status':'SECTION_TOO_LARGE','heading':title,'lines':[start+1,end]}
    return {**result,'status':'FOUND','heading':title,'lines':[start+1,end],'content':content}
