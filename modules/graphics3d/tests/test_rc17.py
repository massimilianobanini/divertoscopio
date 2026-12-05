import json,unittest,subprocess
from pathlib import Path
from pee_bridge import actor_appearance
ROOT=Path(__file__).resolve().parents[1]
class RC17(unittest.TestCase):
 def test_recipe_contract(self):
  path=json.dumps(str(ROOT/'assets/encounters/catalog.js'))
  code=f'const C=require({path});console.log(JSON.stringify(C.environments().flatMap(e=>C.list(e.id).map(a=>C.resolve(e.id,a.id)))));'
  all_recipes=json.loads(subprocess.check_output(['node','-e',code],text=True));self.assertEqual(len(all_recipes),1143)
  unique={a['id']:a for a in all_recipes};self.assertEqual(len(unique),268)
  for a in unique.values():
   x={'type':a['type'],'variant':a['variant']}
   self.assertEqual(actor_appearance(x),{**x,'facing':0},a['id'])

 def test_actual_pee_recipe_delta(self):
  from pee_bridge import convert,exchange
  from test_tactical_real import scene,pv,js_apply
  path=json.dumps(str(ROOT/'assets/encounters/catalog.js'))
  code=f'const C=require({path});console.log(JSON.stringify([C.resolve("castle","guard"),C.resolve("castle","captain")].map(a=>({{type:a.type,variant:a.variant}}))));'
  old,new=json.loads(subprocess.check_output(['node','-e',code],text=True));raw=pv(scene());initial=convert(raw,'rc17');pid=next(e['id'] for e in initial['entities'] if e['owned']);a=convert(raw,'rc17',actor_appearances={pid:old});b=convert(raw,'rc17',actor_appearances={pid:new});delta=exchange(raw,raw,'rc17','rc17-appearance',previous_appearances={pid:old},current_appearances={pid:new});js_apply(a,delta,b)
  aa=next(e for e in a['entities'] if e['owned']);bb=next(e for e in b['entities'] if e['owned']);self.assertEqual((aa['id'],aa['at']),(bb['id'],bb['at']));self.assertEqual(bb['variant'],new['variant']);self.assertNotIn('PRIVATE_',json.dumps(b));self.assertNotIn('CAMERA SEGRETA QA',json.dumps(b))
  with self.assertRaises(ValueError):convert(raw,'rc17',actor_appearances={'PRIVATE_ENEMY':new})
