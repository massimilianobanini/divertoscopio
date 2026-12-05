import unittest,json,subprocess
from pathlib import Path
from test_bridge import view
from pee_bridge import convert
class Kit(unittest.TestCase):
 def test_bridge_valid(self):
  e=dict(id='guard',type='guard',at=[0,0,0],label='Guardia',description='Osservata',memory=False,owned=False,facing=90,offset=[0,0],state='',variant={'visual_scale':1.1,'equipment':'staff','color':'#205080'})
  s=convert(view(),'demo',narrative_entities=[e]);self.assertEqual(next(x for x in s['entities'] if x['id']=='guard'),e)
  root=Path(__file__).resolve().parents[1];subprocess.run(['node','-e',f'const S=require({json.dumps(str(root/"src/state.js"))});S.normalize(JSON.parse(require("fs").readFileSync(0,"utf8")));'],input=json.dumps(s),text=True,check=True)
  for v in [{'base':True},{'visual_scale':False},{'visual_scale':5},{'equipment':'hidden'}]:
   with self.assertRaises(ValueError):convert(view(),'demo',narrative_entities=[{**e,'variant':v}])
if __name__=='__main__':unittest.main()
