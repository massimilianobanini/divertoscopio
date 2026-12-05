"""Integration against a real PEE V0.4D checkout, not a simulator or copied world state.
Set PEE_ADVANCED_PATH to parent directory containing the upstream pee package.
The private QA run verifies Git blobs independently before importing this package.
"""
import os,sys,json,unittest,subprocess,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
sys.path.insert(0,os.environ.get('PEE_ADVANCED_PATH',str(root.parent/'pee_v04d')))
from pee import SceneCombat,CombatSession
from pee_bridge import convert,exchange,publish_authorized,export_authorized

def scene():
 s=SceneCombat(size=1.5,unit='m',ambient=True)
 for x in range(3):
  for y in range(3):s.apply(f'floor-{x}-{y}','cell_set',authorized=True,at=[x,y,0],height_m=0,label='Vestibolo')
 for x in range(2):s.apply(f'upper-{x}','cell_set',authorized=True,at=[x,0,1],height_m=3,label='Piano superiore')
 s.apply('hidden-cell','cell_set',authorized=True,at=[2,3,0],height_m=0,label='CAMERA SEGRETA QA')
 s.apply('conceal','conceal_cell',authorized=True,at=[2,3,0])
 s.apply('wall','wall_set',authorized=True,id='PRIVATE_DOOR',a=[1,1,0],b=[2,1,0],low_m=0,high_m=2.5,label='Porta')
 s.apply('link','link_set',authorized=True,id='PRIVATE_LINK',a=[0,0,0],b=[0,0,1],from_m=0,to_m=3,mode='walk',cost=2)
 s.apply('hero','actor_set',authorized=True,id='PRIVATE_HERO',at=[0,0,0],height_m=0,label='Darian')
 s.apply('enemy','actor_set',authorized=True,id='PRIVATE_ENEMY',at=[1,2,0],height_m=0,label='Nemico segreto QA',secret=True)
 s.apply('upper-observer','actor_set',authorized=True,id='PRIVATE_ALLY',at=[1,0,1],height_m=3,label='Alleato QA')
 s.apply('observe-upper','combat_observe',authorized=True,id='PRIVATE_ALLY')
 s.apply('observe','combat_observe',authorized=True,id='PRIVATE_HERO')
 return CombatSession(s.snapshot(),master=True)

def pv(s):return s.player_output('PRIVATE_HERO','view',master=True)
def commit(s,event_id,op,**args):return s.commit(event_id,op,expected_revision=s.revision,master=True,adapter_receipt='autorizzazione Master fixture QA',**args)
def js_apply(a,d,b):
 code='const S=require('+json.dumps(str(root/'src/state.js'))+');const [a,d,b]=JSON.parse(require("fs").readFileSync(0,"utf8"));const st=new S.Store(a);st.apply(d);const ordered=v=>({...v,cells:[...v.cells].sort((a,b)=>a.at.join().localeCompare(b.at.join())),entities:[...v.entities].sort((a,b)=>a.id.localeCompare(b.id)),edges:[...v.edges].sort((a,b)=>a.id.localeCompare(b.id))});if(S.canonical(ordered(st.view))!==S.canonical(ordered(b)))throw Error("delta diverso");if(st.apply(d)!==false)throw Error("replay");'
 subprocess.run(['node','-e',code],input=json.dumps([a,d,b]),text=True,check=True)
def vertical_scene():
 s=SceneCombat(size=1.5,unit='m',ambient=True)
 s.apply('floor','cell_set',authorized=True,at=[0,0,0],height_m=0,label='Base')
 s.apply('air','cell_set',authorized=True,at=[0,0,1],height_m=3,label='Aria',surface=False)
 s.apply('link','link_set',authorized=True,id='PRIVATE_UP',a=[0,0,0],b=[0,0,1],from_m=0,to_m=3,mode='fly',cost=2)
 s.apply('back','link_set',authorized=True,id='PRIVATE_DOWN',a=[0,0,1],b=[0,0,0],from_m=3,to_m=0,mode='fly',cost=2)
 s.apply('hero','actor_set',authorized=True,id='PRIVATE_HERO',at=[0,0,0],height_m=0,label='Darian',modes=['walk','fly'])
 s.apply('look','combat_observe',authorized=True,id='PRIVATE_HERO')
 return CombatSession(s.snapshot(),master=True)

def light_scene():
 raw=SceneCombat(size=1.5,unit='m',ambient=False)
 for i in range(5):raw.apply('cell'+str(i),'cell_set',authorized=True,at=[i,0,0],height_m=0,label='Cella '+str(i))
 raw.apply('hero','actor_set',authorized=True,id='PRIVATE_HERO',at=[0,0,0],height_m=0,label='Darian',darkvision_m=5)
 raw.apply('light','light_profile_set',authorized=True,id='PRIVATE_LIGHT',at=[0,0,0],height_m=.1,bright_m=1,dim_m=3)
 raw.apply('look','combat_observe',authorized=True,id='PRIVATE_HERO')
 return CombatSession(raw.snapshot(),master=True)

def ladder_scene():
 # An explicitly adjudicated ladder shaft, not an inferred stair or continuous slope.
 s=SceneCombat(size=1.5,unit='m',ambient=True)
 for i,(pos,z,surface,name) in enumerate([([0,0,0],0,True,'Base scala'),([0,0,1],3,False,'Vano scala'),([1,0,1],3,True,'Pianerottolo')]):
  s.apply('ladder-cell'+str(i),'cell_set',authorized=True,at=pos,height_m=z,label=name,surface=surface)
 for i,(a,b,z1,z2) in enumerate([([0,0,0],[0,0,1],0,3),([0,0,1],[1,0,1],3,3),([1,0,1],[0,0,1],3,3),([0,0,1],[0,0,0],3,0)]):
  s.apply('ladder-link'+str(i),'link_set',authorized=True,id='PRIVATE_LADDER_'+str(i),a=a,b=b,from_m=z1,to_m=z2,mode='climb',cost=2)
 s.apply('hero','actor_set',authorized=True,id='PRIVATE_HERO',at=[0,0,0],height_m=0,label='Darian',modes=['walk','climb'])
 s.apply('observe','combat_observe',authorized=True,id='PRIVATE_HERO');return CombatSession(s.snapshot(),master=True)

def ladder_overlay():
 return dict(id='known-ladder',type='ladder',at=[0,0,0],label='Scala a pioli',description='Scala a pioli in legno, alta 3 m, osservata e autorizzata dal Master.',memory=False,owned=False,facing=0,offset=[0,-.3],state='',variant={'height_m':3})

class RealTactical(unittest.TestCase):
 def test_authority_and_secrets(self):
  s=scene();raw=pv(s);out=convert(raw,'real-v04d');self.assertIn([0,0,0],[c['at'] for c in out['cells']]);self.assertNotIn([2,3,0],[c['at'] for c in out['cells']]);self.assertNotIn('PRIVATE_',json.dumps(out));self.assertNotIn('SEGRETA',json.dumps(out));self.assertNotIn('Nemico segreto',json.dumps(out));self.assertEqual(out['entities'][0]['owned'] if out['entities'][0]['id']=='hero' else next(e for e in out['entities'] if e['id']=='hero')['owned'],True)
  with self.assertRaises(ValueError):s.player_output('PRIVATE_HERO','view')
  with self.assertRaises(ValueError):convert(json.loads(s.snapshot(master=True)),'bad')
  commit(s,'hidden-extra','cell_set',at=[20,20,0],height_m=0,label='Segreto lontano')
  # Without a new observation the player projection is exactly unchanged.
  self.assertIsNone(exchange(raw,pv(s),'real-v04d','hidden-no-change'))
 def test_real_movement_and_restore(self):
  s=scene();a=pv(s);commit(s,'move-1','move',id='PRIVATE_HERO',to=[1,0,0],height_m=0);commit(s,'look-1','combat_observe',id='PRIVATE_HERO');b=pv(s);d=exchange(a,b,'real-v04d','step-1');self.assertIsNotNone(d);js_apply(convert(a,'real-v04d'),d,convert(b,'real-v04d'));self.assertEqual(next(e for e in convert(b,'real-v04d')['entities'] if e['owned'])['at'],[1,0,0]);saved=s.snapshot(master=True);r=CombatSession.restore(saved,master=True);self.assertEqual(convert(pv(r),'real-v04d'),convert(b,'real-v04d'))
  with self.assertRaises(ValueError):s.commit('old','move',expected_revision=0,master=True,adapter_receipt='QA',id='PRIVATE_HERO',to=[0,0,0],height_m=0)
 def test_shared_upper_floor_and_rejected_vertical_traversal(self):
  s=scene();a=pv(s);before=s.snapshot(master=True)
  # The straight upward trajectory intersects a solid floor: authoritative PEE must refuse.
  with self.assertRaisesRegex(ValueError,'traiettoria bloccata'):commit(s,'up','move',id='PRIVATE_HERO',to=[0,0,1],height_m=3)
  self.assertEqual(s.snapshot(master=True),before)
  # Share actual observed terrain from the allied observer; no invented knowledge.
  commit(s,'share','share',**{'from':'PRIVATE_ALLY','to':'PRIVATE_HERO'});b=pv(s);one=convert(a,'real-v04d');two=convert(b,'real-v04d');self.assertEqual({c['at'][2] for c in two['cells']},{0,1});self.assertEqual(next(e for e in two['entities'] if e['owned'])['at'],[0,0,0]);self.assertTrue(all(c['memory'] for c in two['cells'] if c['at'][2]==1));self.assertFalse(any('PRIVATE_ALLY' in json.dumps(e) for e in two['entities']));js_apply(one,exchange(a,b,'real-v04d','upper'),two)
 def test_vertical_flight_and_return(self):
  s=vertical_scene();a=pv(s);before=s.snapshot(master=True)
  with self.assertRaises(ValueError):commit(s,'walk-up','move',id='PRIVATE_HERO',to=[0,0,1],height_m=3,mode='walk')
  self.assertEqual(s.snapshot(master=True),before)
  r=commit(s,'fly-up','move',id='PRIVATE_HERO',to=[0,0,1],height_m=3,mode='fly');self.assertEqual(r['result']['height_mm'],3000)
  commit(s,'see-up','combat_observe',id='PRIVATE_HERO');b=pv(s);bb=convert(b,'vertical');self.assertFalse(next(c for c in bb['cells'] if c['at']==[0,0,1])['surface']);self.assertEqual(next(e for e in bb['entities'] if e['owned'])['at'],[0,0,1]);js_apply(convert(a,'vertical'),exchange(a,b,'vertical','fly'),bb)
  restored=CombatSession.restore(s.snapshot(master=True),master=True);self.assertEqual(pv(restored),b)
  commit(restored,'fly-down','move',id='PRIVATE_HERO',to=[0,0,0],height_m=0,mode='fly');commit(restored,'see-down','combat_observe',id='PRIVATE_HERO');c=pv(restored);js_apply(bb,exchange(b,c,'vertical','down'),convert(c,'vertical'));self.assertEqual(next(e for e in c['actors'] if e['visibility']=='owned')['at'],[0,0,0])
 def test_real_light_observation_changes(self):
  s=light_scene();a=pv(s);aa=convert(a,'light')
  self.assertEqual([x.get('illumination') for x in aa['cells']],['bright','dim','dim','darkvision']);self.assertNotIn('PRIVATE_LIGHT',json.dumps(aa));self.assertNotIn([4,0,0],[x['at'] for x in aa['cells']])
  commit(s,'off','light_profile_remove',id='PRIVATE_LIGHT');self.assertIsNone(exchange(a,pv(s),'light','before-observe'));commit(s,'observe-off','combat_observe',id='PRIVATE_HERO');b=pv(s);bb=convert(b,'light');self.assertTrue(all(x['illumination']=='darkvision' for x in bb['cells']));js_apply(aa,exchange(a,b,'light','off'),bb)
 def test_authorized_publish(self):
  s=scene();before=s.snapshot(master=True)
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'player.json';p.write_text('sentinella')
   with self.assertRaises(ValueError):publish_authorized(s,'PRIVATE_HERO','local',p)
   self.assertEqual(p.read_text(),'sentinella')
   rev=publish_authorized(s,'PRIVATE_HERO','local',p,master=True);v=json.loads(p.read_text());self.assertEqual(v['revision'],rev);self.assertEqual(v,export_authorized(s,'PRIVATE_HERO','local',master=True));self.assertNotIn('PRIVATE_',p.read_text());self.assertEqual(s.snapshot(master=True),before);self.assertEqual(list(Path(td).iterdir()),[p])
 def test_wall_open_authorized(self):
  s=scene();a=pv(s);commit(s,'open','wall_state',id='PRIVATE_DOOR',open=True);commit(s,'look','combat_observe',id='PRIVATE_HERO');b=pv(s);aa=convert(a,'real-v04d');bb=convert(b,'real-v04d');self.assertTrue(any(e['state']=='wall' for e in aa['edges']));self.assertTrue(any(e['state']=='open' for e in bb['edges']));js_apply(aa,exchange(a,b,'real-v04d','door'),bb)
 def test_segmented_climb_and_return(self):
  s=ladder_scene();a=pv(s);aa=convert(a,'ladder',narrative_entities=[ladder_overlay()]);self.assertEqual({e['type'] for e in aa['entities'] if e['id']=='known-ladder'},{'ladder'});self.assertNotIn('PRIVATE_',json.dumps(aa));self.assertNotIn([1,0,1],[c['at'] for c in aa['cells']]);
  prev=a
  for i,(to,z) in enumerate([([0,0,1],3),([1,0,1],3),([0,0,1],3),([0,0,0],0)]):
   before=s.snapshot(master=True)
   if i==0:
    with self.assertRaises(ValueError):commit(s,'walk-bad','move',id='PRIVATE_HERO',to=to,height_m=z,mode='walk')
    self.assertEqual(s.snapshot(master=True),before)
   rr=commit(s,'climb-'+str(i),'move',id='PRIVATE_HERO',to=to,height_m=z,mode='climb');self.assertEqual(rr['result']['height_mm'],z*1000);self.assertEqual(rr['result']['cost_cells'],2)
   commit(s,'observe-'+str(i),'combat_observe',id='PRIVATE_HERO');next_view=pv(s);n=convert(next_view,'ladder');js_apply(convert(prev,'ladder'),exchange(prev,next_view,'ladder','step-'+str(i)),n);self.assertEqual(next(e for e in n['entities'] if e['owned'])['at'],to);self.assertNotIn('PRIVATE_',json.dumps(n));prev=next_view
  restored=CombatSession.restore(s.snapshot(master=True),master=True);self.assertEqual(pv(restored),prev)
 def test_explicit_step_animation(self):
  s=scene();a=pv(s);commit(s,'walk-anim','move',id='PRIVATE_HERO',to=[1,0,0],height_m=0);commit(s,'observe-anim','combat_observe',id='PRIVATE_HERO');b=pv(s);d=exchange(a,b,'motion','animated-step',animate_step=True);self.assertEqual(d['motion'],'step');js_apply(convert(a,'motion'),d,convert(b,'motion'));self.assertNotIn('motion',exchange(a,b,'motion','plain-step'))
  s=vertical_scene();a=pv(s);commit(s,'fly-anim','move',id='PRIVATE_HERO',to=[0,0,1],height_m=3,mode='fly');commit(s,'see-anim','combat_observe',id='PRIVATE_HERO')
  with self.assertRaisesRegex(ValueError,'ortogonale'):exchange(a,pv(s),'motion','bad-step',animate_step=True)
if __name__=='__main__':unittest.main()
