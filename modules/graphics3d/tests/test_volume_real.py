"""RC07: actual authorised volume and wall bounds, secrecy and cross-language replay."""
import copy,json,unittest
from test_tactical_real import SceneCombat,CombatSession,pv,commit,js_apply
from pee_bridge import convert,exchange

def scene():
 s=SceneCombat(size=1.5,unit='m',ambient=True)
 for x in range(3):
  for y in range(3):s.apply(f'floor-{x}-{y}','cell_set',authorized=True,at=[x,y,0],height_m=0,label='Vestibolo')
 s.apply('wall','wall_set',authorized=True,id='PRIVATE_WALL',a=[1,1,0],b=[2,1,0],low_m=.75,high_m=2.75,label='Barriera rialzata',opaque=False,blocks=False)
 s.apply('vol','volume_set',authorized=True,id='PRIVATE_VOL',cells=[[1,0,0],[1,1,0]],low_m=.3,high_m=1.5,label='Ingombro noto',opaque=False,blocks=False)
 s.apply('secret','volume_set',authorized=True,id='PRIVATE_SECRET',cells=[[0,1,0]],low_m=.3,high_m=1.5,label='SEGRETO QA',opaque=False,blocks=False,secret=True)
 s.apply('hero','actor_set',authorized=True,id='PRIVATE_HERO',at=[0,0,0],height_m=0,label='Darian');s.apply('observe','combat_observe',authorized=True,id='PRIVATE_HERO');return CombatSession(s.snapshot(),master=True)

class RealVolumes(unittest.TestCase):
 def test_export_and_replay(self):
  s=scene();a=pv(s);out=convert(a,'volumes');v=[e for e in out['entities'] if e['type']=='volume'];self.assertEqual(len(v),2);self.assertTrue(all(e['z']==.3 and e['variant']['height_m']==1.2 for e in v));self.assertNotIn('PRIVATE_',json.dumps(out));self.assertNotIn('SEGRETO QA',json.dumps(out));w=out['edges'][0];self.assertEqual((w['bottom_m'],w['top_m']),(.75,2.75));commit(s,'move-1','move',id='PRIVATE_HERO',to=[1,0,0],height_m=0);commit(s,'look-1','combat_observe',id='PRIVATE_HERO');b=pv(s);d=exchange(a,b,'volumes','step-1');js_apply(out,d,convert(b,'volumes'));r=CombatSession.restore(s.snapshot(master=True),master=True);self.assertEqual(convert(pv(r),'volumes'),convert(b,'volumes'))
 def test_reject_outside_and_missing_fields(self):
  a=pv(scene());b=copy.deepcopy(a);b['volumes'][0]['cells'].append([99,99,0]);self.assertRaises(ValueError,convert,b,'bad');b=copy.deepcopy(a);b['volumes'][0]['high']=b['volumes'][0]['low'];self.assertRaises(ValueError,convert,b,'bad');b=copy.deepcopy(a);b['volumes'][0]['secret']=True;self.assertRaises(ValueError,convert,b,'bad')
if __name__=='__main__':unittest.main()
