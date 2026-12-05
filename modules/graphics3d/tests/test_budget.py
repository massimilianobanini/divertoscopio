import sys,unittest,tempfile,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'governance'))
from budget_check import evaluate,metrics,disk,tree
class Budget(unittest.TestCase):
 def test_counts(self):
  m=metrics({'modules/graphics3d/a':(100,'a'),'modules/graphics3d/b/x':(50,'b'),'core/a':(10,'c')});self.assertEqual(m['tree_bytes'],160);self.assertEqual(m['graphics_bytes'],150);self.assertEqual(m['directory_entries'],2);self.assertEqual(m['directory_depth'],3)
 def test_stop_and_unmeasured(self):
  a=evaluate({'x':(9_000_000,'a')});self.assertEqual(a['measured_gate'],'STOP');self.assertFalse(a['complete']);self.assertEqual(next(x for x in a['checks'] if x['metric']=='pages_bytes')['status'],'NOT_MEASURED')
 def test_delta_and_warn(self):
  a=evaluate({'a':(1_100_000,'x'),'new':(2,'z')},{'a':(1,'y'),'gone':(1,'w')});self.assertEqual(a['metrics']['changed_paths'],3);self.assertEqual(a['metrics']['added_or_changed_bytes'],1_100_002);self.assertEqual(a['measured_gate'],'WARN')
 def test_directory_cap(self):
  a=evaluate({f'x/{i}':(1,str(i)) for i in range(500)});self.assertEqual(a['measured_gate'],'STOP')
 def test_disk_matches_git(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'a').write_bytes(b'original');subprocess.run(['git','init','-q',d],check=True);subprocess.run(['git','-C',d,'add','a'],check=True);subprocess.run(['git','-C',d,'-c','user.name=QA','-c','user.email=qa@example.invalid','commit','-qm','fixture'],check=True);self.assertEqual(tree(root,'HEAD'),disk(root));(root/'a').write_bytes(b'other');self.assertNotEqual(tree(root,'HEAD'),disk(root))
 def test_symlink_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'x').symlink_to('/tmp');self.assertRaises(ValueError,disk,p)
if __name__=='__main__':unittest.main()
