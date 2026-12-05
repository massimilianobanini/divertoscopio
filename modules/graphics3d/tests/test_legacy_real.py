"""End-to-end actual PEE legacy -> bridge -> JS Store. Supply checkout/file via PEE_LEGACY_PATH."""
import os,sys,importlib.util,unittest,copy,json,subprocess,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from legacy_bridge import convert_legacy,legacy_delta
P=Path(os.environ.get('PEE_LEGACY_PATH',str(ROOT.parent/'pee'/'pee.py')))
@unittest.skipUnless(P.is_file(),'Original PEE legacy source unavailable')
class RealLegacy(unittest.TestCase):
 def setUp(self):
  spec=importlib.util.spec_from_file_location('upstream_pee',P); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);self.cls=m.Dungeon;self.d=m.Dungeon(721);self.d.apply('group','group',group='player');self.d.apply('grid','mode',mode='grid')
 def view(self):return self.d.view('player')
 def project(self,v):return convert_legacy(v,'test',scale=1.5)
 def delta(self,a,b,e):return legacy_delta(a,b,'test',e,scale=1.5)
 def js(self,start,deltas,end):
  script='const S=require('+json.dumps(str(ROOT/'src/state.js'))+');const [v,ds,end]=JSON.parse(require("fs").readFileSync(0,"utf8"));const st=new S.Store(v);for(const d of ds){if(!st.apply(d))throw Error("not applied");if(st.apply(d)!==false)throw Error("replay");}const canon=x=>S.canonical({...x,cells:[...x.cells].sort((a,b)=>a.at.join().localeCompare(b.at.join())),edges:[...x.edges].sort((a,b)=>a.id.localeCompare(b.id)),entities:[...x.entities].sort((a,b)=>a.id.localeCompare(b.id))});if(canon(st.view)!==canon(end))throw Error("diff mismatch");'
  subprocess.run(['node','-e',script],input=json.dumps([start,deltas,end]),text=True,check=True)
 def test_actual_five_rooms_and_return(self):
  initial=self.view();old=initial;deltas=[];room='R0';doors=[]
  for i in range(4):
   x=self.d.apply('expand'+str(i),'expand',room=room,kind='Sala '+str(i+2));doors.append(x['door']);self.assertIsNone(self.delta(old,self.view(),'hidden'+str(i)))
   self.d.apply('discover'+str(i),'discover',group='player',door=x['door']);new=self.view();deltas.append(self.delta(old,new,'discover'+str(i)));old=new
   self.d.apply('move'+str(i),'move',group='player',door=x['door']);new=self.view();deltas.append(self.delta(old,new,'move'+str(i)));old=new;room=x['room']
  self.assertEqual(len(self.project(old)['cells']),45)
  for i,door in enumerate(reversed(doors)):
   self.d.apply('return'+str(i),'move',group='player',door=door);new=self.view();deltas.append(self.delta(old,new,'return'+str(i)));old=new
  self.assertEqual(self.project(old)['entities'][0]['id'],'hero');self.assertEqual(self.project(old)['entities'][0]['at'],[1,1,0]);self.js(self.project(initial),deltas,self.project(old))
  restored=self.cls.restore(self.d.snapshot());self.assertEqual(restored.view('player'),old)
 def test_hidden_and_locked(self):
  start=self.view();r=self.d.apply('secret','expand',room='R0',kind='SECRET-NEVER-SEND',locked=True,secret=True);self.assertEqual(self.project(start),self.project(self.view()))
  with self.assertRaises(ValueError):self.d.apply('bad','discover',group='player',door=r['door'])
  self.d.apply('ok','discover',group='player',door=r['door'],authorized=True);v=self.project(self.view());self.assertEqual(len(v['cells']),9);self.assertNotIn('SECRET-NEVER-SEND',json.dumps(v));self.assertNotIn(r['room'],json.dumps(v));self.assertEqual(len(v['entities']),1)
  with self.assertRaises(ValueError):self.d.apply('locked','move',group='player',door=r['door'])
  self.d.apply('unlock','unlock',group='player',door=r['door'],authorized=True);self.d.apply('move','move',group='player',door=r['door']);self.assertEqual(len(self.project(self.view())['cells']),18)
 def test_bad_projection(self):
  for edit in [lambda v:v.update(state={}),lambda v:v['rooms'][0].pop('rect'),lambda v:v['rooms'][0].update(rect=[0,0,3,3,1])]:
   v=self.view();edit(v)
   with self.assertRaises(ValueError):self.project(v)
if __name__=='__main__':unittest.main()
