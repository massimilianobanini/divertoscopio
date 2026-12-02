import json, random, copy, xml.etree.ElementTree as ET
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modules" / "pee"))
from pee import Dungeon,render_svg,canonical
results=[]
def test(name, fn):
    try:
        fn();results.append((name,'PASS',''))
    except Exception as e:results.append((name,'FAIL',repr(e)))
def reject(fn):
    try:fn()
    except (ValueError, KeyError, TypeError):return
    raise AssertionError('operazione accettata')
def make(secret=False,locked=False):
    d=Dungeon(42);d.apply('g','group',group='A');e=d.apply('e','expand',room='R0',secret=secret,locked=locked);return d,e['room'],e['door']
def atomic(d,fn):
    before=d.snapshot();reject(fn);assert d.snapshot()==before

def idempotence():
    d,r,p=make();s=d.snapshot();assert d.apply('e','expand',room='R0',secret=False,locked=False)=={'room':r,'door':p};assert s==d.snapshot()
def conflict():
    d,r,p=make();atomic(d,lambda:d.apply('e','expand',room='R0',secret=True,locked=False))
def secret():
    d,r,p=make(True);assert d.view('A')['doors']==[];atomic(d,lambda:d.apply('d','discover',group='A',door=p));d.apply('d','discover',group='A',door=p,authorized=True);assert d.view('A')['doors'][0]['b'] is None

def locks():
    d,r,p=make(locked=True);d.apply('d','discover',group='A',door=p);atomic(d,lambda:d.apply('m','move',group='A',door=p));atomic(d,lambda:d.apply('u','unlock',group='A',door=p));d.apply('u','unlock',group='A',door=p,authorized=True);d.apply('m','move',group='A',door=p);assert d.view('A')['current']==r

def unknown_move():
    d,r,p=make();atomic(d,lambda:d.apply('m','move',group='A',door=p))
def split():
    d,r,p=make();d.apply('s','split',parent='A',group='B');d.apply('d','discover',group='A',door=p);d.apply('m','move',group='A',door=p);assert d.view('B')['current']=='R0' and d.view('B')['doors']==[] and len(d.view('B')['rooms'])==1

def split_observation():
    d,r,p=make(locked=True);d.apply('d','discover',group='A',door=p);d.apply('s','split',parent='A',group='B');q=d.apply('e2','expand',room='R0')['door'];d.apply('d2','discover',group='B',door=q);d.apply('m2','move',group='B',door=q);d.apply('u','unlock',group='A',door=p,authorized=True);assert next(x for x in d.view('B')['doors'] if x['id']==p)['locked'] is True

def map_modes():
    d,r,p=make(True);d.apply('grid','mode',mode='grid');before=d.snapshot();v=d.view('A');assert len(v['rooms'])==1 and v['doors']==[] and 'rect' in v['rooms'][0];xml=render_svg(v);ET.fromstring(xml);assert r not in xml and d.snapshot()==before;d.apply('graph','mode',mode='graph');assert 'rect' not in d.view('A')['rooms'][0]

def receipt_mutation():
    d,r,p=make();a=d.apply('e','expand',room='R0',secret=False,locked=False);a['room']='evil';assert d.apply('e','expand',room='R0',secret=False,locked=False)['room']==r

def view_mutation():
    d,r,p=make();before=d.snapshot();v=d.view('A');v['rooms'][0]['kind']='evil';assert d.snapshot()==before

def restore():
    d,r,p=make();d.apply('d','discover',group='A',door=p);d.apply('m','move',group='A',door=p);s=d.snapshot();assert Dungeon.restore(s).snapshot()==s

def corrupt():
    d,r,p=make();s=json.loads(d.snapshot());s['state']['groups']['A']['room']=r;reject(lambda:Dungeon.restore(json.dumps(s)))
def dup_event():
    d,r,p=make();s=json.loads(d.snapshot());s['events'].append(s['events'][-1]);reject(lambda:Dungeon.restore(json.dumps(s)))
def dup_key():
    d,r,p=make();s=d.snapshot();reject(lambda:Dungeon.restore(s[:-1]+',"version":"PEE-0.1"}'))
def seed_type():
    for x in (True,1.2,'42',None):reject(lambda:Dungeon(x))
def invalid_flags():
    d,r,p=make();atomic(d,lambda:d.apply('f','expand',room='R0',secret=1));atomic(d,lambda:d.apply('k','expand',room='R0',kind=''))
def capacity():
    d=Dungeon(1)
    for i in range(4):d.apply(str(i),'expand',room='R0')
    atomic(d,lambda:d.apply('5','expand',room='R0'))
def invalid_connect():
    d,r,p=make();atomic(d,lambda:d.apply('c','connect',a='R0',b=r));atomic(d,lambda:d.apply('c','connect',a=r,b=r))
def deterministic():
    a,r,p=make();b,r,p=make();assert a.snapshot()==b.snapshot()
def unreachable():
    d,r,p=make(locked=True);assert d.reachable('R0')=={'R0'};assert d.reachable('R0',ignore_locks=True)=={'R0',r}
def unknown_start():
    d,r,p=make();reject(lambda:d.reachable('DOES_NOT_EXIST'))
def unknown_arg():
    d,r,p=make();atomic(d,lambda:d.apply('x','mode',mode='grid',unexpected=123))
def blank_group():
    d,r,p=make();atomic(d,lambda:d.apply('x','group',group='   '))
def grid_render_hidden():
    d,r,p=make();d.apply('d','discover',group='A',door=p);d.apply('grid','mode',mode='grid');v=d.view('A');assert len(v['doors'])==1;svg=render_svg(v);assert '<path' in svg # known exit should be visible even when next room is unknown
for f in [idempotence,conflict,secret,locks,unknown_move,split,split_observation,map_modes,receipt_mutation,view_mutation,restore,corrupt,dup_event,dup_key,seed_type,invalid_flags,capacity,invalid_connect,deterministic,unreachable,unknown_start,unknown_arg,blank_group,grid_render_hidden]:test(f.__name__,f)
# 100 seeds x 30 expansions, plus roundtrip on every seed
for seed in range(100):
    def fuzz(seed=seed):
        d=Dungeon(seed);rng=random.Random(seed);d.apply('g','group',group='A')
        for i in range(30):
            available=[rid for rid,r in d.s['rooms'].items() if any((r['slot'][0]+dx,r['slot'][1]+dy,r['slot'][2]) not in {tuple(v['slot']) for v in d.s['rooms'].values()} for dx,dy in [(1,0),(0,1),(-1,0),(0,-1)])]
            d.apply(f'e{i}','expand',room=rng.choice(available),locked=bool(rng.randrange(2)),secret=bool(rng.randrange(2)))
        assert len(d.s['rooms'])==31 and len({tuple(v['slot']) for v in d.s['rooms'].values()})==31
        assert len(d.reachable('R0',ignore_locks=True))==31
        assert Dungeon.restore(d.snapshot()).snapshot()==d.snapshot()
        assert d.view('A')['rooms']==[{'id':'R0','kind':'entrata'}] and d.view('A')['doors']==[]
    test(f'fuzz_{seed}',fuzz)

def inputs():
 d,r,p=make(); cases=[('group',{'group':'\t\n'}),('split',{'parent':'A','group':'  '}),('expand',{'room':'R0','x':1}),('connect',{'a':'R0','b':r,'extra':True}),('discover',{'group':'A','door':p,'authorized':1}),('unlock',{'group':'A','door':p,'authorized':'yes'}),('move',{'group':'A','door':p,'extra':True}),('mode',{}),('mode',{'mode':'graph','foo':0}),('not-real',{})]
 for op,args in cases:atomic(d,lambda op=op,args=args:d.apply('bad',op,**args))
 reject(lambda:d.reachable('R0',ignore_locks=1))
def malformed_restore():
 d,r,p=make(); base=json.loads(d.snapshot())
 for edit in [lambda s:s.update(extra=1),lambda s:s.update(events={}),lambda s:s['events'][0].update(extra=1),lambda s:s['events'][0].update(args=[]),lambda s:s.update(version='future')]:
  s=json.loads(d.snapshot());edit(s);reject(lambda:Dungeon.restore(json.dumps(s)))
def exit_legend():
 d,r,p=make(secret=True,locked=True);d.apply('grid','mode',mode='grid');assert 'Uscite note' not in render_svg(d.view('A'))
 d.apply('d','discover',group='A',door=p,authorized=True);before=d.snapshot();svg=render_svg(d.view('A'));ET.fromstring(svg);assert 'Uscite note' in svg and p in svg and r not in svg and 'chiusa' in svg and d.snapshot()==before
 d.apply('u','unlock',group='A',door=p,authorized=True);assert 'aperta' in render_svg(d.view('A'));d.apply('m','move',group='A',door=p);assert 'Uscite note' not in render_svg(d.view('A'))
def legacy():
    # Fixture exported by the unmodified V0.5 blob 159bd0f.
    snapshot='{"events":[{"args":{"group":"A"},"id":"g","op":"group"},{"args":{"room":"R0"},"id":"e","op":"expand"},{"args":{"door":"D0","group":"A"},"id":"d","op":"discover"},{"args":{"door":"D0","group":"A"},"id":"m","op":"move"}],"seed":19,"state":{"doors":{"D0":{"a":"R0","b":"R1","locked":false,"secret":false}},"groups":{"A":{"door_observations":{"D0":false},"known_doors":["D0"],"known_rooms":["R0","R1"],"room":"R1"}},"mode":"graph","rooms":{"R0":{"kind":"entrata","slot":[0,0,0]},"R1":{"kind":"stanza","slot":[-1,0,0]}}},"version":"PEE-0.1"}'
    assert Dungeon.restore(snapshot).snapshot()==snapshot
for fn in [inputs,malformed_restore,exit_legend,legacy]:test(fn.__name__,fn)
# 300 randomized sessions, with moves, discovery, split, checkpoint, repeat and map rendering.
for seed in range(300):
 def scenario(seed=seed):
  rng=random.Random(seed);d=Dungeon(seed);d.apply('g','group',group='A');g='A';d.apply('s','split',parent='A',group='B')
  for i in range(20):
   g=rng.choice(['A','B']);current=d.view(g)['current'];used={tuple(v['slot']) for v in d.s['rooms'].values()};x,y,z=d.s['rooms'][current]['slot'];free=any((x+dx,y+dy,z) not in used for dx,dy in [(1,0),(0,1),(-1,0),(0,-1)])
   if free:
    e=d.apply(f'e{i}','expand',room=current,locked=bool(rng.randrange(2)),secret=bool(rng.randrange(2)));p=e['door'];d.apply(f'd{i}','discover',group=g,door=p,authorized=True)
    if d.s['doors'][p]['locked']:d.apply(f'u{i}','unlock',group=g,door=p,authorized=True)
    d.apply(f'm{i}','move',group=g,door=p);s=d.snapshot();d.apply(f'm{i}','move',group=g,door=p);assert s==d.snapshot()
   else:
    p=next(k for k,v in d.s['doors'].items() if current in (v['a'],v['b']));d.apply(f'd{i}','discover',group=g,door=p,authorized=True)
    if d.s['doors'][p]['locked']:d.apply(f'u{i}','unlock',group=g,door=p,authorized=True)
    d.apply(f'm{i}','move',group=g,door=p)
   d.apply(f'grid{i}','mode',mode='grid');s=d.snapshot();v=d.view(g);assert set(x['id'] for x in v['rooms'])==set(d.s['groups'][g]['known_rooms']);ET.fromstring(render_svg(v));assert s==d.snapshot()
  assert Dungeon.restore(d.snapshot()).snapshot()==d.snapshot()
 test(f'campaign_{seed}',scenario)

failed=[x for x in results if x[1]!="PASS"]
print(json.dumps({"total":len(results),"pass":len(results)-len(failed),"fail":failed},ensure_ascii=False))
raise SystemExit(bool(failed))
