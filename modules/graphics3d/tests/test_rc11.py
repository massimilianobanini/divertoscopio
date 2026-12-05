import copy,json,subprocess,unittest
from pathlib import Path
from test_bridge import view
from pee_bridge import convert,exchange,digest,export_authorized,publish_authorized
from test_tactical_real import scene,pv,js_apply,commit
class RC11(unittest.TestCase):
 def test_props(self):
  root=Path(__file__).resolve().parents[1];types=json.loads((root/'governance/rc11-kit.json').read_text())['types'];a=view();entities=[dict(id=t,type=t,at=[0,0,0],label=t,description='Osservato',memory=False,owned=False,facing=90,offset=[0,0],state='',variant={'visual_scale':.8,'color':'#445566'}) for t in types];out=convert(a,'demo',narrative_entities=entities);self.assertEqual(len(out['entities']),16)
  subprocess.run(['node','-e',f'const S=require({json.dumps(str(root/"src/state.js"))});S.normalize(JSON.parse(require("fs").readFileSync(0,"utf8")));'],input=json.dumps(out),text=True,check=True)
 def test_surface_materials(self):
  a=view();base=convert(a,'demo')
  for material in ('concrete','tile','carpet'):
   out=convert(a,'demo',surface_materials={'0,0,0':material});self.assertEqual(out['cells'][0],{**base['cells'][0],'material':material});d=exchange(a,a,'demo','material',current_materials={'0,0,0':material});js_apply(base,d,out)
  for bad in ({'0,0,0':'arbitrary'},{'2,2,0':'tile'}):
   with self.assertRaises(ValueError):convert(a,'demo',surface_materials=bad)
if __name__=='__main__':unittest.main()
