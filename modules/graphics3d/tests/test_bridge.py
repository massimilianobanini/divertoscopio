import sys,unittest,copy,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pee_bridge import convert,exchange

def view():return {'grid':{'kind':'square','size':'5','unit':'ft','size_m':'1.5240','diagonal':'orthogonal'},'cells':[{'at':[0,0,0],'z':0,'surface':True,'cost':1,'label':'terreno','visibility':'visible_at_last_observation'}],'actors':[{'at':[0,0,0],'z':0,'label':'Darian','footprint':[[0,0]],'visibility':'owned'}],'walls':[{'a':[0,0,0],'direction':[1,0,0],'low':0,'high':2500,'open':False,'label':'parete'}],'volumes':[],'links':[],'basis':'ultima osservazione autorizzata; non stato live'}
class Bridge(unittest.TestCase):
 def test_valid(self):
  v=view();s=convert(v,'demo');self.assertEqual(s['scale'],1.524);self.assertEqual(s['entities'][0]['id'],'hero');self.assertEqual(s['edges'][0]['state'],'wall');self.assertEqual(s,convert(v,'demo'))
 def test_reject(self):
  for modify in [lambda v:v.update(state={}),lambda v:v['grid'].update(kind='hex_pointy'),lambda v:v['volumes'].append({}),lambda v:v['actors'][0].update(secret=True),lambda v:v['cells'][0].update(surface='false')]:
   v=view();modify(v)
   with self.assertRaises(ValueError):convert(v,'demo')
 def test_no_hidden_wall(self):
  v=view();s=convert(v,'demo');self.assertNotIn('secret',json.dumps(s));self.assertNotIn('high',json.dumps(s));self.assertEqual(s['edges'][0]['state'],'wall')
 def test_js_contract(self):
  path=Path(__file__).resolve().parents[1]/'src/state.js';r=subprocess.run(['node','-e',f'let S=require({json.dumps(str(path))});let d=JSON.parse(require("fs").readFileSync(0,"utf8"));S.normalize(d)'],input=json.dumps(convert(view(),'demo')),text=True);self.assertEqual(r.returncode,0)
 def test_delta_matches_js_and_no_change(self):
  a=view();b=copy.deepcopy(a);b['cells'].append({**b['cells'][0],'at':[1,0,0]});b['actors'][0]['at']=[1,0,0]
  self.assertIsNone(exchange(a,a,'demo','same'))
  d=exchange(a,b,'demo','evt');self.assertEqual(len(d['ops']),2)
  path=Path(__file__).resolve().parents[1]/'src/state.js';r=subprocess.run(['node','-e',f'let S=require({json.dumps(str(path))});let [v,d,n]=JSON.parse(require("fs").readFileSync(0,"utf8"));let s=new S.Store(v);s.apply(d);if(S.canonical(s.view)!==S.canonical(n))process.exit(1);if(s.apply(d)!==false)process.exit(2);'],input=json.dumps([convert(a,'demo'),d,convert(b,'demo')]),text=True);self.assertEqual(r.returncode,0)
 def test_link_directions_and_floor(self):
  v=view();v['cells'].append({**v['cells'][0],'at':[0,0,1],'z':3000,'visibility':'memory'});v['links'].append({'a':[0,0,0],'b':[0,0,1],'z1':0,'z2':3000,'mode':'walk'});s=convert(v,'demo');links=[e for e in s['entities'] if e['id'].startswith('link-')];self.assertEqual(len(links),2);self.assertIn('partenza',next(e['description'] for e in links if e['at'][2]==0));self.assertIn('arrivo',next(e['description'] for e in links if e['at'][2]==1));self.assertTrue(next(e['memory'] for e in links if e['at'][2]==1));v['links'][0]['b']=[0,0,2]
  with self.assertRaises(ValueError):convert(v,'demo')
 def test_edge_orientation_stable(self):
  v=view();v['cells'].append({**v['cells'][0],'at':[1,0,0]});a=convert(v,'demo');v['walls'][0].update(a=[1,0,0],direction=[-1,0,0]);b=convert(v,'demo');self.assertEqual(a,b)
 def test_reject_unsafe_narrative(self):
  v=view();e=dict(id='key',type='key',at=[0,0,0],label='Chiave',description='Osservata',memory=False,owned=False,facing=0,offset=[0,0],state='',variant={});self.assertEqual(len(convert(v,'demo',narrative_entities=[e])['entities']),2)
  for bad in [{**e,'variant':{'hidden':'x'}},{**e,'offset':[2,0]},{**e,'owned':True},{**e,'type':'secret'}]:
   with self.assertRaises(ValueError):convert(v,'demo',narrative_entities=[bad])
  v['cells'][0]['visibility']='memory'
  with self.assertRaises(ValueError):convert(v,'demo',narrative_entities=[e])
if __name__=='__main__':unittest.main()
