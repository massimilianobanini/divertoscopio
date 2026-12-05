import json,unittest,copy,subprocess
from pathlib import Path
from pee_bridge import GENERATED,convert,exchange,actor_appearance,digest
from test_bridge import view
from test_tactical_real import SceneCombat,CombatSession,pv,commit,js_apply
R=Path(__file__).resolve().parents[1]

def large_scene():
 s=SceneCombat(size=1.5,unit='m',ambient=True)
 for x in range(6):
  for y in range(5):s.apply(f'floor-{x}-{y}','cell_set',authorized=True,at=[x,y,0],height_m=0,label='Sala')
 s.apply('hero','actor_set',authorized=True,id='PRIVATE_HERO',at=[0,0,0],height_m=0,label='Esploratore')
 s.apply('dragon','actor_set',authorized=True,id='PRIVATE_DRAGON',at=[2,2,0],height_m=0,label='Drago osservato',footprint=[[0,0],[0,1],[1,0],[1,1]],body_m=3,eye_m=2)
 s.apply('look','combat_observe',authorized=True,id='PRIVATE_HERO')
 return CombatSession(s.snapshot(),master=True)

def projection(s):return convert(pv(s),'rc18-multi',actor_appearances={ 'hero':{'type':'humanoid','variant':{'species':'human','role':'ranger'}},'known-'+digest('Drago osservato'):{'type':'creature','variant':{'family':'dragon','wings':'large'}}})

class RC18(unittest.TestCase):
 def test_contract(self):
  self.assertEqual(GENERATED,json.loads((R/'governance/rc18-miniatures.json').read_text()));actual=json.loads(subprocess.check_output(['node','-e',f'console.log(JSON.stringify(require({json.dumps(str(R/"src/state.js"))}).miniatureOptions()))'],text=True));self.assertEqual(actual,GENERATED)
  for family in GENERATED['enums']['family']:actor_appearance({'type':'creature','variant':{'family':family}})
 def test_partial_and_memory(self):
  a=view();a['actors'][0]['footprint']=[[0,0],[1,0]];self.assertNotIn('footprint',convert(a,'rc18')['entities'][0]);a['cells'].append({**a['cells'][0],'at':[1,0,0],'visibility':'memory'});self.assertNotIn('footprint',convert(a,'rc18')['entities'][0]);a['cells'][-1]['visibility']='visible_at_last_observation';self.assertEqual(convert(a,'rc18')['entities'][0]['footprint'],[[0,0],[1,0]])
 def test_invalid_footprint(self):
  for fp in [[],[[1,0]],[[0,0],[0,0]],[[0,0],[9,0]],[[0,0],[True,0]],[[0,0],[1.5,0]]]:
   a=view();a['actors'][0]['footprint']=fp
   with self.assertRaises(ValueError):convert(a,'rc18')
 def test_pee_move_and_delta(self):
  s=large_scene();raw=pv(s);a=projection(s);id='known-'+digest('Drago osservato');d=next(e for e in a['entities'] if e['id']==id);self.assertEqual(d['footprint'],[[0,0],[0,1],[1,0],[1,1]])
  commit(s,'dragon-walk','move',id='PRIVATE_DRAGON',to=[3,2,0],height_m=0);commit(s,'observe2','combat_observe',id='PRIVATE_HERO');b=projection(s);e=next(e for e in b['entities'] if e['id']==id);self.assertEqual(e['at'],[3,2,0]);self.assertEqual(e['footprint'],d['footprint']);self.assertNotIn('PRIVATE_',json.dumps(b))
  mapping={x['id']:{'type':x['type'],'variant':x['variant']} for x in a['entities']};delta=exchange(raw,pv(s),'rc18-multi','dragon-step',previous_appearances=mapping,current_appearances=mapping);js_apply(a,delta,b)
 def test_multicell_motion_not_certified(self):
  a=view();a['actors'][0]['footprint']=[[0,0],[1,0]];a['cells'] += [{**a['cells'][0],'at':[x,0,0]} for x in [1,2]];b=copy.deepcopy(a);b['actors'][0]['at']=[1,0,0]
  with self.assertRaises(ValueError):exchange(a,b,'rc18','step',animate_step=True)
