"""Exercise the experimental adapter against the public PEE, not private patches."""
import copy,json,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent),str(HERE.parent.parent/'pee_v04d')]
from bridge57 import convert57
from pee import SceneCombat

def sample(kind):
    s=SceneCombat(kind=kind,size=1.5,unit='m');n=0
    def apply(op,**kw):
        nonlocal n;n+=1;s.apply('demo-'+str(n),op,authorized=True,**kw)
    for q in range(3):
        for r in range(3):apply('cell_set',at=[q,r,0],height_m=0,label='Pietra')
    apply('actor_set',id='demo-pg',label='PG',at=[0,0,0],height_m=0,range_m=30)
    apply('actor_set',id='demo-enemy',label='Nemico',at=[2,2,0],height_m=0)
    apply('actor_set',id='demo-hidden',label='DEMO_SENTINEL_NOT_VISIBLE',at=[1,1,0],height_m=0,secret=True)
    apply('observe_precise',id='demo-pg')
    return s,apply,s.query('view',observer='demo-pg')
class BridgePreview(unittest.TestCase):
    def test_native_player_safe(self):
        for k in ('hex_pointy','hex_flat'):
            s,_,raw=sample(k);snapshot=s.snapshot();before=copy.deepcopy(raw);v=convert57(raw,'demo-view');self.assertEqual(v['topology'],k);self.assertEqual({tuple(c['at']) for c in v['cells']},{tuple(c['at']) for c in raw['cells']});self.assertTrue(all(e['type']=='marker' for e in v['entities']));self.assertNotIn('DEMO_SENTINEL_NOT_VISIBLE',json.dumps(v));self.assertEqual(raw,before);self.assertEqual(s.snapshot(),snapshot)
    def test_volume_rejected(self):
        for k in ('hex_pointy','hex_flat'):
            s,apply,_=sample(k);apply('volume_set',id='demo-volume',cells=[[0,0,0]],low_m=0,high_m=1,opaque=False,blocks=False,label='Volume');apply('observe_precise',id='demo-pg');raw=s.query('view',observer='demo-pg');self.assertTrue(raw['volumes']);self.assertRaises(ValueError,convert57,raw,'demo-view')
    def test_invalid_shapes_rejected(self):
        _,_,raw=sample('hex_pointy')
        for edit in (lambda x:x.update(master_state={}),lambda x:x['actors'][0].update(at=[99,99,0]),lambda x:x['cells'].append(x['cells'][0])):
            q=copy.deepcopy(raw);edit(q);self.assertRaises(ValueError,convert57,q,'demo-view')
if __name__=='__main__':unittest.main()
