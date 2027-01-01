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
    if not path.is_relative_to(root/'adapters') or path!=root/r['path'] or not path.is_file() or path.stat().st_size>100_000:raise ValueError('Percorso adapter non valido')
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


def lookup_mechanics(profile,event,*,expected_edition,root=ROOT,scope_confirmed=False,noncommercial_confirmed=False):
    """Optional scoped retrieval of typed, original rule summaries; never resolves a roll."""
    root=Path(root).resolve()
    meta=lookup(profile,root=root)
    if scope_confirmed is not True or expected_edition!=meta['edition']:
        raise ValueError('Perimetro o edizione non confermati')
    if meta['mode']=='NC_SA' and noncommercial_confirmed is not True:
        raise ValueError('Uso non commerciale non confermato')
    if not isinstance(event,str) or not re.fullmatch(r'[a-z_]{1,64}',event):raise ValueError('Evento non valido')
    item=_index(root)[profile].get('mechanics')
    if item is None:return {**meta,'status':'NOT_AVAILABLE','records':[]}
    expected=Path(meta['path']).with_name('MECHANICS.json')
    if not isinstance(item,dict) or set(item)!={'path','sha256'} or item['path']!=expected.as_posix():raise ValueError('Percorso meccaniche non valido')
    p=(root/expected).resolve()
    if p!=root/expected or p.parent!=(root/Path(meta['path']).parent).resolve() or not p.is_relative_to(root/'adapters') or not p.is_file() or p.stat().st_size>100_000:raise ValueError('Archivio incompatibile')
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=item['sha256']:raise ValueError('Hash meccaniche incoerente')
    d=json.loads(raw)
    if set(d)!={'format','profile','edition','records'} or d['format']!='DIV-MECHANICS-1' or d['profile']!=profile or d['edition']!=expected_edition or not isinstance(d['records'],list) or len(d['records'])>100:raise ValueError('Schema meccaniche incompatibile')
    rows={}
    for r in d['records']:
        if not isinstance(r,dict) or set(r)!={'id','kind','events','owner','window','source','requires','rule','teach'} or not isinstance(r['id'],str) or not re.fullmatch(r'[A-Z0-9-]{1,32}',r['id']) or r['id'] in rows:raise ValueError('Record incompatibile')
        if r['kind'] not in ('SRD_SUMMARY','PRODUCT_GUIDANCE') or not all(isinstance(r[k],str) and 0<len(r[k])<=4000 for k in ('owner','window','source','rule')) or not isinstance(r['teach'],str) or len(r['teach'])>4000:raise ValueError('Record incompatibile')
        if not all(isinstance(r[k],list) and len(r[k])<=32 and all(isinstance(x,str) for x in r[k]) and len(set(r[k]))==len(r[k]) for k in ('events','requires')):raise ValueError('Riferimenti incompatibili')
        if r['kind']=='SRD_SUMMARY' and not r['source'].startswith('https://bladesinthedark.com/'):raise ValueError('Fonte non ammessa nel pilot')
        if r['kind']=='PRODUCT_GUIDANCE' and r['source']!='core/CORE.md':raise ValueError('Fonte di prodotto non ammessa')
        rows[r['id']]=r
    if any(not set(r['requires'])<=set(rows) for r in rows.values()):raise ValueError('Riferimento mancante')
    todo=[r['id'] for r in rows.values() if event in r['events']];found=set()
    while todo:
        k=todo.pop()
        if k not in found:found.add(k);todo.extend(rows[k]['requires'])
    return {**meta,'status':'FOUND' if found else 'NOT_FOUND','records':[r for k,r in rows.items() if k in found]}


def review_blades_window(event,context,*,expected_edition,scope_confirmed=False,root=ROOT):
    """Review caller-verified context. Advisory only: never authorizes or applies a change."""
    info=lookup_mechanics('blades-in-the-dark',event,expected_edition=expected_edition,scope_confirmed=scope_confirmed,root=root)
    if not isinstance(context,dict):raise ValueError('Contesto non valido')
    status='REVIEW_REQUIRED'; reasons=[]
    if info['status']!='FOUND':status='NOT_FOUND'
    elif event=='score_obstacle':
        # Missing evidence is not evidence that the player understands. This is
        # an advisory result, never a new mandatory question or pre-gate action.
        phase=context.get('phase'); relevant=context.get('relevant')
        beginner=context.get('beginner'); taught=context.get('taught'); needs_help=context.get('needs_help',False)
        if type(needs_help) is not bool:
            status='REVIEW_REQUIRED'; reasons.append('Verificare il bisogno di aiuto esplicitamente espresso')
        elif phase not in ('score','downtime','free_play','engagement') or type(relevant) is not bool:
            status='REVIEW_REQUIRED'; reasons.append('Verificare fase e pertinenza dai dati disponibili')
        elif phase!='score' or not relevant:
            status='NO_AUTOMATIC_PROMPT'
        elif needs_help:
            status='OFFER_HELP'
        elif type(beginner) is not bool or type(taught) is not bool:
            status='REVIEW_REQUIRED'; reasons.append('Verificare le evidenze didattiche disponibili; non presumere competenza')
        else:
            status='OFFER_HELP' if beginner and not taught else 'NO_AUTOMATIC_PROMPT'
    elif event=='flashback_requested':
        if context.get('contradicts_established') is not False:reasons.append('Verificare che non contraddica fatti stabiliti')
        if context.get('cost_confirmed') is not True:reasons.append('Il Master determina costo e fattibilità prima della scelta')
        if context.get('player_consented') is not True:reasons.append('Attendere decisione del giocatore')
        status='STOP' if reasons else 'REVIEW_WITH_ADAPTER'
    elif event=='action_roll_pending':
        if not all(context.get(k) is True for k in ('goal_confirmed','action_confirmed','position_confirmed','effect_confirmed','pool_confirmed')):reasons.append('Completare finestra di azione')
        if any(type(context.get(k)) is not bool for k in ('push_bonus','devils_bargain_bonus')):reasons.append('Verificare bonus')
        elif context['push_bonus'] and context['devils_bargain_bonus']:reasons.append('Bonus ordinari incompatibili')
        if context.get('dice_source_confirmed') is not True:reasons.append('Concordare fonte casuale reale')
        status='STOP' if reasons else 'REVIEW_WITH_ADAPTER'
    elif event=='resistance_pending':
        if context.get('already_resisted') is not False:reasons.append('Verificare che la conseguenza non sia già stata resistita')
        if context.get('consequence_confirmed') is not True or context.get('gm_adjudicated') is not True:reasons.append('Verificare conseguenza e decisione del Master')
        if context.get('player_consented') is not True or context.get('dice_source_confirmed') is not True:reasons.append('Attendere scelta e fonte del tiro')
        status='STOP' if reasons else 'REVIEW_WITH_ADAPTER'
    return {'status':status,'reasons':reasons,'records':info['records'],'applied':False,'roll_generated':False}


def lookup_calculator(profile, *, expected_edition, scope_confirmed=False, root=ROOT):
    """Validate the optional capsule metadata, never execute a file or generate a roll."""
    root=Path(root).resolve();meta=lookup(profile,root=root)
    if scope_confirmed is not True or expected_edition!=meta['edition']:
        raise ValueError('Perimetro o edizione non confermati')
    item=_index(root)[profile].get('calculator')
    if item is None:return {**meta,'status':'NOT_AVAILABLE'}
    folder=Path(meta['path']).parent/'math'
    expected=(folder/'calculator.py').as_posix();notice=(folder/'LICENSE-NOTICE.md').as_posix()
    if not isinstance(item,dict) or set(item)!={'path','sha256','notice','notice_sha256'} or item['path']!=expected or item['notice']!=notice:
        raise ValueError('Calcolatore non valido')
    path=(root/expected).resolve();n=(root/notice).resolve();base=(root/folder).resolve()
    if path!=root/expected or n!=root/notice or path.parent!=base or n.parent!=base or not path.is_relative_to(root/'adapters') or not path.is_file() or not n.is_file() or path.stat().st_size>100_000:
        raise ValueError('Percorso non valido')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:raise ValueError('Hash calcolatore incoerente')
    if n.stat().st_size>100_000 or hashlib.sha256(n.read_bytes()).hexdigest()!=item['notice_sha256']:raise ValueError('Hash notice incoerente')
    return {**meta,'status':'FOUND','calculator':item,'applied':False,'roll_generated':False}


def lookup_bibliography(profile, *, trigger, expected_edition, scope_confirmed=False, root=ROOT):
    """Resolve only the selected profile bibliography on one of two explicit triggers.

    This is optional offline metadata, not a network request or licence decision.
    No bibliography content is loaded or returned to the caller.
    """
    if trigger not in ('deep_dive', 'claim'):
        raise ValueError('Consultazione REFERENCES non richiesta')
    root=Path(root).resolve()
    meta=lookup(profile,root=root)
    if scope_confirmed is not True or expected_edition!=meta['edition']:
        raise ValueError('Perimetro o edizione non confermati')
    item=_index(root)[profile].get('bibliography')
    if item is None:return {**meta,'status':'NOT_AVAILABLE'}
    expected=Path(meta['path']).with_name('REFERENCES.md').as_posix()
    if not isinstance(item,dict) or set(item)!={'path','sha256','scope'} or item['path']!=expected or item['scope']!='identification_and_requested_reading_only':
        raise ValueError('Riferimenti non validi')
    path=(root/expected).resolve()
    if not path.is_relative_to(root/'adapters') or path!=root/expected or not path.is_file() or path.stat().st_size>100_000:
        raise ValueError('Percorso riferimenti non valido')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:
        raise ValueError('Hash riferimenti incoerente')
    return {**meta,'status':'FOUND','bibliography':dict(item),'external_access':False,'content_returned':False}


def lookup_generic_calculator(tool, *, scope_confirmed=False, root=ROOT):
    """Explicit, generic calculator only; no route, ruleset switch or execution."""
    if tool not in ('gumshoe-one-2-one','partition-tools') or scope_confirmed is not True:
        raise ValueError('Ausilio generico o perimetro non confermati')
    root=Path(root).resolve()
    _index(root)
    data=json.loads((root/'library/RULES-INDEX.json').read_text(encoding='utf-8'))
    item=data.get('generic_calculators',{}).get(tool)
    base=Path('library/calculators')/tool
    expected=(base/'calculator.py').as_posix(); notice=(base/'LICENSE-NOTICE.md').as_posix()
    if not isinstance(item,dict) or set(item)!={'path','sha256','notice','notice_sha256','scope'} or item['path']!=expected or item['notice']!=notice or item['scope']!='generic_only':
        raise ValueError('Metadati ausilio non validi')
    for key,h in [('path','sha256'),('notice','notice_sha256')]:
        p=root/item[key]
        if p.resolve()!=p or not p.is_file() or p.stat().st_size>100_000 or hashlib.sha256(p.read_bytes()).hexdigest()!=item[h]:
            raise ValueError('Integrità ausilio non verificata')
    return {'status':'FOUND','tool':tool,'calculator':dict(item),'applied':False,'roll_generated':False,'route_selected':False}
