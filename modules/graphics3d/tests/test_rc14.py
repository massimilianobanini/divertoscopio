import json,unittest,subprocess
from pathlib import Path
from pee_bridge import GENERATED,actor_appearance,convert
from test_bridge import view
R=Path(__file__).resolve().parents[1]
class RC14(unittest.TestCase):
 def test_contract(self):
  old=json.loads((R/'governance/rc14-miniatures.json').read_text());self.assertTrue(all(set(vals)<=set(GENERATED["enums"][k]) for k,vals in old["enums"].items()));a=json.loads(subprocess.check_output(['node','-e',f'console.log(JSON.stringify(require({json.dumps(str(R/"src/state.js"))}).miniatureOptions()))'],text=True));self.assertEqual(a,GENERATED)
 def test_recipes(self):
  for a in json.loads((R/'governance/rc14-recipes.json').read_text()).values():self.assertEqual(actor_appearance(a)['variant'],a['variant'])
 def test_new_props(self):
  k=json.loads((R/'governance/rc14-kit.json').read_text());es=[dict(id=t,type=t,at=[0,0,0],label=t,description='Osservato',memory=False,owned=False,facing=0,offset=[0,0],state='',variant={}) for t in k['types']];self.assertEqual(len(convert(view(),'test',narrative_entities=es)['entities']),1+len(es))
 def test_invalid(self):
  for v in [{'species':'drow','marking':'secret'},{'species':'drow','garment':'unknown'},{'family':'hydra','damage':99}]:
   with self.assertRaises(ValueError):actor_appearance({'type':'creature' if 'family'in v else 'humanoid','variant':v})
 def test_actual_actor_delta(self):
  from test_tactical_real import scene,pv,js_apply
  from pee_bridge import exchange
  raw=pv(scene());initial=convert(raw,'rc14');pid=next(e['id'] for e in initial['entities'] if e['owned']);a={'type':'humanoid','variant':{'species':'drow','role':'assassin','marking':'scar','hand':'rapier'}};b={'type':'creature','variant':{'family':'manticore','wings':'large'}}
  # Synthetic authorized appearance-only changes in a real PEE projection.
  v=convert(raw,'rc14',actor_appearances={pid:a});w=convert(raw,'rc14',actor_appearances={pid:b});d=exchange(raw,raw,'rc14','new-rc14-appearance',previous_appearances={pid:a},current_appearances={pid:b});js_apply(v,d,w);old=next(e for e in v['entities'] if e['owned']);new=next(e for e in w['entities'] if e['owned']);self.assertEqual(old['at'],new['at']);self.assertEqual(old['id'],new['id']);self.assertEqual(new['variant']['family'],'manticore')
