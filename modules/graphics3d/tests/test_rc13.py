import json,unittest,subprocess,copy
from pathlib import Path
from pee_bridge import GENERATED,actor_appearance,convert,exchange
from test_bridge import view
from test_tactical_real import scene,pv,js_apply
ROOT=Path(__file__).resolve().parents[1]
class RC13(unittest.TestCase):
 def test_contract_matches(self):
  expected=json.loads((ROOT/'governance/rc13-miniatures.json').read_text());self.assertTrue(all(set(vals)<=set(GENERATED["enums"][k]) for k,vals in expected["enums"].items()))
  actual=json.loads(subprocess.check_output(['node','-e',f'console.log(JSON.stringify(require({json.dumps(str(ROOT/"src/state.js"))}).miniatureOptions()))'],text=True));self.assertEqual(actual,GENERATED)
 def test_all_anatomies(self):
  for t,key in [('humanoid','species'),('creature','family')]:
   for val in GENERATED['enums'][key]:self.assertEqual(actor_appearance({'type':t,'variant':{key:val}})['variant'][key],val)
  for role in GENERATED['enums']['role']:actor_appearance({'type':'humanoid','variant':{'species':'dwarf','role':role,'hand':'hammer'}})
 def test_reject(self):
  for t,v in [('humanoid',{}),('humanoid',{'species':'human','base':True}),('creature',{'family':'dragon','role':'wizard'}),('creature',{'family':'dragon','visual_scale':True}),('humanoid',{'species':'elf','hand':['sword']}),('humanoid',{'species':'elf','skin':'#fff'}),('humanoid',{'species':'elf','hp':20})]:
   with self.assertRaises(ValueError):actor_appearance({'type':t,'variant':v})
 def test_actual_pee_actor_delta(self):
  s=scene();raw=pv(s);a=convert(raw,'rc13');hero=next(e for e in a['entities'] if e['owned']);pid=hero['id'];v={'type':'humanoid','variant':{'species':'dwarf','role':'cleric','hand':'mace','offhand':'shield','beard':'long'}};w=copy.deepcopy(v);w['variant']['hand']='staff';a=convert(raw,'rc13',actor_appearances={pid:v});b=convert(raw,'rc13',actor_appearances={pid:w});d=exchange(raw,raw,'rc13','new-look',previous_appearances={pid:v},current_appearances={pid:w});js_apply(a,d,b)
  aa=next(e for e in a['entities'] if e['owned']);bb=next(e for e in b['entities'] if e['owned']);self.assertEqual(aa['at'],bb['at']);self.assertEqual(aa['id'],bb['id']);self.assertEqual(aa['variant']['hand'],'mace');self.assertEqual(bb['variant']['hand'],'staff');self.assertNotIn('PRIVATE_HERO',json.dumps(b))
  with self.assertRaises(ValueError):convert(raw,'rc13',actor_appearances={'PRIVATE_ENEMY':{'type':'creature','variant':{'family':'dragon'}}})
