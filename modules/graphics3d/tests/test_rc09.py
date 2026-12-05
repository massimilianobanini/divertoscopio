import unittest,json,subprocess,copy
from pathlib import Path
from test_bridge import view
from pee_bridge import convert,exchange
class NewKit(unittest.TestCase):
 def test_materials(self):
  a=view();out=convert(a,'demo',surface_materials={'0,0,0':'wood'});self.assertEqual(out['cells'][0]['material'],'wood');self.assertEqual(out['cells'][0]['z'],0)
  for bad in [{'9,9,0':'wood'},{'0,0,0':'secret'},[]]:
   with self.assertRaises(ValueError):convert(a,'demo',surface_materials=bad)
  for key,val in [('surface',False),('visibility','memory')]:
   v=copy.deepcopy(a);v['cells'][0][key]=val
   with self.assertRaises(ValueError):convert(v,'demo',surface_materials={'0,0,0':'wood'})
 def test_bridge_all_props_and_js(self):
  root=Path(__file__).resolve().parents[1];types=json.loads((root/'governance/rc09-kit.json').read_text())['types'];a=view();entities=[dict(id=t,type=t,at=[0,0,0],label=t,description='Osservato',memory=False,owned=False,facing=90,offset=[0,0],state='',variant={'visual_scale':.8,'color':'#445566'}) for t in types];out=convert(a,'demo',narrative_entities=entities,surface_materials={'0,0,0':'marble'});self.assertEqual(len(out['entities']),17)
  subprocess.run(['node','-e',f'const S=require({json.dumps(str(root/"src/state.js"))});S.normalize(JSON.parse(require("fs").readFileSync(0,"utf8")));'],input=json.dumps(out),text=True,check=True)
  for variant in [{'base':True},{'visual_scale':2},{'equipment':'staff'},{'color':['#123456']},{'robe':True}]:
   with self.assertRaises(ValueError):convert(a,'demo',narrative_entities=[{**entities[0],'variant':variant}])
 def test_material_delta(self):
  a=view();d=exchange(a,a,'demo','material',previous_materials={'0,0,0':'wood'},current_materials={'0,0,0':'marble'});self.assertEqual(len(d['ops']),1);self.assertEqual(d['ops'][0]['value']['material'],'marble');self.assertIsNone(exchange(a,a,'demo','same',previous_materials={'0,0,0':'wood'},current_materials={'0,0,0':'wood'}))
if __name__=='__main__':unittest.main()
