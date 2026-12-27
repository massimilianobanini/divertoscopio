"""Deterministic tests of bounded mathematical helpers, not playtests."""
import importlib.util,sys,unittest,json,hashlib,copy,tempfile,shutil
from pathlib import Path
from fractions import Fraction
from itertools import product
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'library'))
from rules_lookup import lookup, lookup_calculator

PROFILES=('ars-magica-5e-standard','breathless-2e','everyone-is-john-2002','wildsea-basic-2023','fate-of-cthulhu','pathfinder-2e-remaster')
def load(name):
    p=ROOT/'adapters'/name/'math'/'calculator.py' if name in PROFILES else ROOT/'library/calculators/gumshoe-one-2-one/calculator.py'
    key='capsule_'+name.replace('-','_');spec=importlib.util.spec_from_file_location(key,p);mod=importlib.util.module_from_spec(spec);sys.modules[key]=mod;spec.loader.exec_module(mod);return mod
AM,BR,EIJ,WS,FA,PF=map(load,PROFILES);GU=load('gumshoe')

class Scoped(unittest.TestCase):
    def test_registered_tools(self):
        for p in PROFILES:
            with self.subTest(p=p):
                e=lookup(p,root=ROOT)['edition'];v=lookup_calculator(p,expected_edition=e,scope_confirmed=True,root=ROOT)
                self.assertEqual(v['status'],'FOUND');self.assertFalse(v['applied']);self.assertFalse(v['roll_generated'])
                for args in ({'expected_edition':'other','scope_confirmed':True},{'expected_edition':e,'scope_confirmed':False}):
                    with self.assertRaises(ValueError):lookup_calculator(p,root=ROOT,**args)
    def test_gumshoe_is_not_branded_route(self):
        e=lookup('cthulhu-confidential',root=ROOT)['edition'];self.assertEqual(lookup_calculator('cthulhu-confidential',expected_edition=e,scope_confirmed=True,root=ROOT)['status'],'NOT_AVAILABLE')
        for f in (ROOT/'library/calculators/gumshoe-one-2-one').iterdir():
            if f.is_file():self.assertNotIn('cthulhu confidential',f.read_text().lower());self.assertNotIn('the yellow king',f.read_text().lower())
    def test_no_preload(self):
        m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text());self.assertEqual(m['pre_gate'],['BOOTSTRAP.md']);self.assertFalse(any('/math/' in x or '/calculators/' in x for x in m['post_gate_order']))
    def test_tamper(self):
        p=PROFILES[0];e=lookup(p,root=ROOT)['edition']
        with tempfile.TemporaryDirectory() as t:
            r=Path(t);(r/'library').mkdir();shutil.copy2(ROOT/'library/RULES-INDEX.json',r/'library/RULES-INDEX.json');shutil.copytree(ROOT/'adapters'/p,r/'adapters'/p)
            self.assertEqual(lookup_calculator(p,expected_edition=e,scope_confirmed=True,root=r)['status'],'FOUND')
            f=r/'adapters'/p/'math/calculator.py';raw=f.read_bytes();f.write_bytes(raw+b'\n# tamper');
            with self.assertRaises(ValueError):lookup_calculator(p,expected_edition=e,scope_confirmed=True,root=r)
            f.write_bytes(raw);notice=r/'adapters'/p/'math/LICENSE-NOTICE.md';nr=notice.read_bytes();notice.write_bytes(nr+b'\n# tamper');
            with self.assertRaises(ValueError):lookup_calculator(p,expected_edition=e,scope_confirmed=True,root=r)
            notice.write_bytes(nr);f=r/'library/RULES-INDEX.json';j=json.loads(f.read_text());next(x for x in j['profiles'] if x['id']==p)['calculator']['path']='../../etc/passwd';f.write_text(json.dumps(j))
            with self.assertRaises(ValueError):lookup_calculator(p,expected_edition=e,scope_confirmed=True,root=r)
    def test_ars_simple_and_explosions(self):
        self.assertEqual([AM.simple_die(x) for x in range(10)],[10,*range(1,10)])
        for k,last in product(range(5),range(2,10)):
            self.assertEqual(AM.stress_die([1]*k+[last],0).value,last*2**k)
        self.assertEqual(AM.stress_die([1,0],0).value,20)
    def test_ars_botch_enumeration(self):
        for n in range(4):
            counts=Counter(AM.stress_die([0],n,d).botches for d in product(range(10),repeat=n))
            self.assertEqual(AM.botch_probability(n),Fraction(10**n-counts[0],10**(n+1)))
            for k in range(1,n+1):self.assertEqual(AM.botch_severity_probability(n,k),Fraction(counts[k],10**(n+1)))
            self.assertEqual(sum(AM.botch_severity_probability(n,k) for k in range(n+1)),1)
    def test_ars_xp_roundtrip(self):
        for kind,scale in [('art',1),('ability',5)]:
            for level in range(50):
                v=scale*sum(range(1,level+1));self.assertEqual(AM.xp_required(level,kind),v);self.assertEqual(AM.xp_score(v,kind),(level,0))
        self.assertEqual(AM.grant_xp(10,100,'ability',2),(15,5))
    def test_ars_invalid(self):
        for rolls,n,checks in [([],0,[]),([1],0,[]),([0],1,[]),([4],1,[0]),([True],0,[]),([1,4,5],0,[])]:
            with self.assertRaises(ValueError):AM.stress_die(rolls,n,checks)
    def test_breathless_distribution(self):
        for d in product(BR.DICE,repeat=2):
            c=Counter(max(a,b) for a,b in product(range(1,d[0]+1),range(1,d[1]+1)))
            self.assertEqual(BR.distribution(d),{k:Fraction(c[k],d[0]*d[1]) for k in range(1,max(d)+1)})
            self.assertEqual(sum(BR.bands(d).values()),1)
    def test_breathless_step_and_check(self):
        for i,n in enumerate(BR.DICE):
            for pos,delta in [('bad',-1),('standard',0),('good',1)]:
                d=BR.DICE[max(0,min(i+delta,4))];self.assertEqual(BR.effective(n,pos),d)
                for result in range(1,d+1):
                    p=BR.Participant('A','s',n,pos);r=BR.check([p],[result]);self.assertEqual(r['changes'][0]['new_rating'],BR.DICE[max(0,i-1)]);self.assertEqual(p.rating,n);self.assertEqual(r['result'],result)
        r=BR.check([BR.Participant('A','a',6),BR.Participant('B','b',8)],[2,5]);self.assertEqual(r['outcome'],'full');self.assertTrue(r['shared_risk'])
    def test_breathless_invalid_and_grit(self):
        for p,r in [(BR.Participant('A','s',6,grit=True),5),(BR.Participant('A','s',6),7),(BR.Participant('A','s',6,'absolute'),2),(BR.Participant('A','s',6,grit=0),1)]:
            with self.assertRaises(ValueError):BR.check([p],[r])
        with self.assertRaises(ValueError):BR.check([BR.Participant('A','s',6)]*2,[1,2])
    def test_breathless_items(self):
        for n in BR.DICE:
            for s in (False,True):
                for r in range(1,n+1):
                    got=BR.item_use(n,s,r)
                    if r<=2 and (s or n==4):self.assertIsNone(got['rating'])
                    elif r<=2:self.assertEqual(got['rating'],BR.step(n,-1))
                    else:self.assertEqual(got['rating'],n);self.assertEqual(got['stressed'],s or r<=4)
    def test_eij_probability_and_spend(self):
        for skilled,spent in product((False,True),range(11)):
            r=[EIJ.action(skilled,spent,10,x) for x in range(1,7)];self.assertEqual(EIJ.probability(skilled,spent),Fraction(sum(a['success'] for a in r),6));self.assertTrue(all(a['remaining']==10-spent for a in r))
    def test_eij_auction_grid(self):
        b={'A':7,'B':10}
        for a,z in product(range(8),range(11)):
            r=EIJ.auction({'A':a,'B':z},b)
            if a==z==0:self.assertEqual(r['status'],'ruling_required')
            elif a==z:self.assertEqual(r['status'],'tie_pending');self.assertEqual(EIJ.auction({'A':a,'B':z},b,tie_winner='B')['balances'],{'A':7,'B':10-z})
            elif a>z:self.assertEqual(r['balances'],{'A':7-a,'B':10})
            else:self.assertEqual(r['balances'],{'A':7,'B':10-z})
            self.assertEqual(b,{'A':7,'B':10})
    def test_eij_invalid(self):
        for bids in ({'A':8,'B':0},{'A':True,'B':0},{'A':1,'C':1}):
            with self.assertRaises(ValueError):EIJ.auction(bids,{'A':7,'B':10})
        with self.assertRaises(ValueError):EIJ.auction({'A':1,'B':0},{'A':7,'B':10},tie_winner='B')
        with self.assertRaises(ValueError):EIJ.action(True,11,10,3)
    def test_wildsea_pool_enumeration(self):
        # Independent order-statistics reference; test every pool up to 4, every cut.
        for n in range(1,5):
            for cut in range(n):
                counts=Counter()
                for ds in product(range(1,7),repeat=n):
                    kept=sorted(ds)[:n-cut];top=kept[-1];expected=('triumph' if top==6 else 'conflict' if top>=4 else 'disaster',any(kept[i]==kept[i-1] for i in range(1,len(kept))))
                    r=WS.resolve_pool(ds,cut);self.assertEqual((r['outcome'],r['twist']),expected);counts[expected]+=1
                self.assertEqual(WS.distribution(n,cut),{k:Fraction(v,6**n) for k,v in counts.items()})
    def test_wildsea_invalid(self):
        for ds,cut in [((),0),((1,2),2),((True,),0),((7,),0),((1,)*7,0),((1,),-1)]:
            with self.assertRaises(ValueError):WS.resolve_pool(ds,cut)
    def test_fate_distribution(self):
        vals=[sum(d) for d in product((-1,0,1),repeat=4)]
        self.assertEqual(FA.distribution(),dict(sorted(Counter(vals).items())))
        self.assertEqual(FA.distribution(True),dict(sorted(Counter(a-b for a in vals for b in vals).items())))
        for i in range(-10,11):
            for active in (False,True):self.assertEqual(sum(FA.probabilities(i,0,active=active).values()),1)
    def test_fate_margins(self):
        for ds in product((-1,0,1),repeat=4):
            for target in range(-4,5):
                m=sum(ds)-target;r=FA.resolve(ds,0,target);self.assertEqual(r['margin'],m);self.assertEqual(r['outcome'],'failure' if m<0 else 'tie' if m==0 else 'style' if m>=3 else 'success')
    def test_fate_invalid(self):
        for ds in [(),(1,2,0,0),(True,0,0,0)]:
            with self.assertRaises(ValueError):FA.resolve(ds,0,0)
    def test_pathfinder_grid(self):
        for mod,dc in product(range(-5,21),range(1,41)):
            expected=[0]*4
            for die in range(1,21):
                total=die+mod;r=0 if total<=dc-10 else 1 if total<dc else 3 if total>=dc+10 else 2
                if die==1:r=max(0,r-1)
                elif die==20:r=min(3,r+1)
                self.assertEqual(PF.check(die,mod,dc)['degree'],r);expected[r]+=1
            self.assertEqual(PF.distribution(mod,dc),tuple(Fraction(v,20) for v in expected))
    def test_pathfinder_map(self):
        for i in range(9):self.assertEqual(PF.attack_penalty(i,False),[0,-5,-10][min(i,2)]);self.assertEqual(PF.attack_penalty(i,True),[0,-4,-8][min(i,2)])
        for args in [(True,0,10),(21,0,10),(1,0.5,10)]:
            with self.assertRaises(ValueError):PF.check(*args)
    def test_gumshoe_challenge(self):
        for hold,advance in [(3,6),(4,7),(5,9)]:
            for face in range(1,7):
                r=GU.challenge([face],0,hold,advance,2);self.assertEqual(r['band'],'advance' if face>=advance else 'hold' if face>=hold else 'setback');self.assertEqual(r['advance_with_unused'],face>=advance)
                if face>=advance:
                    with self.assertRaises(ValueError):GU.challenge([face,1],0,hold,advance,2)
        self.assertEqual(GU.challenge([2,5],0,4,7,2)['band'],'advance')
    def test_gumshoe_distribution(self):
        for n in range(1,4):
            for hold,advance in [(3,6),(4,7),(5,9)]:
                vals=[sum(d) for d in product(range(1,7),repeat=n)];self.assertEqual(GU.fixed_distribution(n,0,hold,advance),{'setback':Fraction(sum(v<hold for v in vals),len(vals)),'hold':Fraction(sum(hold<=v<advance for v in vals),len(vals)),'advance':Fraction(sum(v>=advance for v in vals),len(vals))})
    def test_gumshoe_invalid(self):
        for args in [([1],0,5,4,2),([7],0,4,7,2),([1,2],0,4,7,1),([True],0,4,7,2)]:
            with self.assertRaises(ValueError):GU.challenge(*args)
if __name__=='__main__':unittest.main()
