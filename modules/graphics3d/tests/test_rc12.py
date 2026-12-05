import copy,json,subprocess,unittest
from pathlib import Path
from test_bridge import view
from pee_bridge import convert,exchange,digest,export_authorized,publish_authorized
from test_tactical_real import scene,pv,js_apply,commit
class RC12(unittest.TestCase):
 def test_props(self):
  root=Path(__file__).resolve().parents[1];types=json.loads((root/'governance/rc12-kit.json').read_text())['types'];a=view();entities=[dict(id=t,type=t,at=[0,0,0],label=t,description='Osservato',memory=False,owned=False,facing=90,offset=[0,0],state='',variant={'visual_scale':.8,'color':'#445566'}) for t in types];out=convert(a,'demo',narrative_entities=entities);self.assertEqual(len(out['entities']),16)
  subprocess.run(['node','-e',f'const S=require({json.dumps(str(root/"src/state.js"))});S.normalize(JSON.parse(require("fs").readFileSync(0,"utf8")));'],input=json.dumps(out),text=True,check=True)
 def test_reject_unauthorized_props(self):
  a=view();e=dict(id='pod',type='cryo_pod',at=[999,999,0],label='Capsula',description='Osservata',memory=False,owned=False,facing=0,offset=[0,0],state='',variant={});
  with self.assertRaises(ValueError):convert(a,'demo',narrative_entities=[e])
if __name__=='__main__':unittest.main()
