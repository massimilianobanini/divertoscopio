"""Static release checks. No external API or claim of human actual-play."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
import hashlib, json, re, subprocess, sys, unicodedata
ROOT=Path(__file__).resolve().parents[1]
def read(p):return (ROOT/p).read_text(encoding="utf-8")
def normalize(x):
    return " ".join("".join(c for c in unicodedata.normalize("NFD",x) if not unicodedata.combining(c)).lower().split())
registry=read("SYSTEM-SUPPORT.md")
rows=[]
for line in registry.splitlines():
    if line.startswith("|") and "[ADAPTER.md]" in line:
        cells=[c.strip() for c in line.split("|")]
        rows.append((cells[1],cells[2],cells[3],cells[4],re.search(r"\(([^)]+)\)",cells[5]).group(1)))
assert len(rows)==33 and len({row[0] for row in rows})==33 and len({row[4] for row in rows})==33
aliases={}
declarations=[]
for ident,name,names,mode,path in rows:
    assert (ROOT/path).is_file(),path
    for companion in ("SOURCES.md","CULTURAL-REFERENCES.md","SCENE-DIRECTION.md"):
        assert (ROOT/path).with_name(companion).is_file(), (path,companion)
    for alias in names.split(";"):
        alias=alias.strip();key=normalize(alias)
        assert aliases.get(key,ident)==ident,(alias,ident)
        aliases[key]=ident;declarations.append((alias,ident))
assert len(declarations)==88 and len(aliases)==86
variant_count=0
for alias,ident in declarations:
    for variant in (alias,alias.upper(),"   "+alias.replace(" ","   ")+"  ","".join(c for c in unicodedata.normalize("NFD",alias) if not unicodedata.combining(c))):
        assert aliases[normalize(variant)]==ident,(alias,variant)
        variant_count+=1
negatives=("D&D 3.5","D&D 4e","Dungeonslayers","Fiasco 2020","Pathfinder 2e","Sine Requie 2e","Lex Arcana 7","Draw Steel 2027","Family & Mixed Age","Daggerheart 1.0","D&D 2024 and D&D 2014")
assert all(normalize(x) not in aliases for x in negatives)
assert (ROOT/"adapters/family-mixed-age/ADAPTER.md").is_file()
start=read("START-HERE.md")
fallback=start.split("<!-- ROUTING-SNAPSHOT-BEGIN -->",1)[1].split("<!-- ROUTING-SNAPSHOT-END -->",1)[0]
for row in rows:
    assert "| "+" | ".join(row)+" |" in fallback,row
assert sum(1 for line in fallback.splitlines() if line.startswith("|") and "adapters/" in line)==33
assert "## STATO PUBBLICO ATTUALE" in read("KNOWN-LIMITATIONS.md")
current=("README.md","BOOTSTRAP.md","START-HERE.md","KNOWN-LIMITATIONS.md","RUNTIME-HOTFIX-V0.3.2.md","core/CORE.md","player/PLAYER.md","master/MASTER.md","protocols/PROTOCOLS.md","SYSTEM-SUPPORT.md","index.html")
assert all("V0.5.1" in read(p) for p in current)
online=read("START-HERE-ONLINE.md")
assert "V0.5.1" in online
assert "Questo file resta il contratto completo" not in online
assert "i percorsi fallback contenuti in questo file" not in online
assert "riportata qui sotto soltanto" not in online
assert "<!-- ROUTING-SNAPSHOT-BEGIN -->" not in online
assert "FALLBACK CORE MINIMO — USA QUESTO" not in online
def fast_menu(s):
    match=re.search(r"“\*\*GIOCA SUBITO\*\*[\s\S]*?cambiamo\*\*.”",s)
    assert match, "Schermata canonica assente"
    return match.group(0)
assert fast_menu(read("BOOTSTRAP.md"))==fast_menu(start)==fast_menu(online)
assert "START-HERE-ONLINE.md" in read("README.md").split("-->")[0]
assert "Design Lab" in read("BOOTSTRAP.md") and "Design Lab" in start
subprocess.run([sys.executable,str(ROOT/"tools/build_online_start.py"),"--check"],check=True)
paths=set()
for name in current+("START-HERE-ONLINE.md","modules/PEE.md"):
    for target in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)",read(name)):
        url=urlsplit(target)
        if url.scheme or url.netloc or not url.path:continue
        target_path=(ROOT/name).parent/unquote(url.path)
        assert target_path.exists(),(name,target)
        paths.add(target_path.resolve())
html=read("index.html")
ids=re.findall(r'\bid="([^"]+)"',html)
assert len(ids)==len(set(ids))
for target in re.findall(r'data-github-file="([^"]+)"',html):
    assert (ROOT/target).is_file(),target
for target in re.findall(r'(?:src|href)="([^"]+)"',html):
    url=urlsplit(target)
    if not url.scheme and not url.netloc and url.path:
        assert (ROOT/unquote(url.path)).exists(),target
culture=ROOT/"adapters/brancalonia-5e2014"
index=json.loads((culture/"SECTION-INDEX-V063.json").read_text(encoding="utf-8"))
assert len(index)==66
for key,entry in index.items():
    blob=(culture/entry["file"]).read_bytes()
    chunk=blob[entry["start_byte"]:entry["end_byte"]]
    assert 0<=entry["start_byte"]<entry["end_byte"]<=len(blob),key
    assert hashlib.sha256(chunk).hexdigest()==entry["sha256"],key
    assert chunk.startswith(entry["heading"].encode("utf-8")),key
print(json.dumps({"routes":len(rows),"alias_declarations":len(declarations),"distinct_normalized_aliases":len(aliases),"alias_variants_pass":variant_count,"negative_aliases_pass":len(negatives),"fallback_rows":33,"culture_index_entries":len(index),"relative_link_targets":len(paths),"result":"PASS"},ensure_ascii=False))
