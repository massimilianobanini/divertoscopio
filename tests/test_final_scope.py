"""Offline checks of selected route/guide integrity; not actual play or a licence decision."""
import json, tempfile, shutil, unittest, hashlib
from pathlib import Path
from library.route_preflight import check_route, review_setting, SETTING_GUIDES, VARIANTS
ROOT=Path(__file__).resolve().parents[1]
ROWS=json.loads((ROOT/'library/RULES-INDEX.json').read_text())['profiles']
BY_ID={r['id']:r for r in ROWS}

class FinalScope(unittest.TestCase):
    def fixture(self, profile, extra=()):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);r=Path(tmp.name)
        row=BY_ID[profile]
        for p in ('SYSTEM-SUPPORT.md','SYSTEM-QUICKSTARTS.md','library/RULES-INDEX.json','library/RUNTIME-MANIFEST.json',row['path'],row['quickstart']['path'],*extra):
            q=r/p;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/p,q)
        return r
    def route(self,profile='heart-core',root=ROOT,mode='assist',**kw):
        return check_route(profile,edition=BY_ID[profile]['edition'],requested_mode=mode,scope_confirmed=True,conditions_confirmed=True,noncommercial_confirmed=True,root=root,**kw)
    def setting(self,setting,profile,version,**kw):
        return review_setting(setting,profile=profile,edition=kw.pop('edition',BY_ID[profile]['edition']),version=version,intent=kw.pop('intent','prepare'),gate_passed=kw.pop('gate_passed',True),scope_confirmed=kw.pop('scope_confirmed',True),root=kw.pop('root',ROOT),**kw)
    def test_quickstart_hashes_for_all_routes(self):
        for row in ROWS:
            with self.subTest(profile=row['id']):
                q=row['quickstart'];self.assertEqual(hashlib.sha256((ROOT/q['path']).read_bytes()).hexdigest(),q['sha256'])
                args={'variant':VARIANTS[row['id']][0]} if row['id'] in VARIANTS else ({'host_profile':'dnd_2014'} if row['id']=='mythic-gme-2e' else {})
                self.assertEqual(self.route(row['id'],**args)['status'],'CONSISTENT')
    def test_registry_mode_tamper(self):
        r=self.fixture('heart-core');p=r/'SYSTEM-QUICKSTARTS.md';s=p.read_text();line=next(l for l in s.splitlines() if '(adapters/heart-core/QUICKSTART.md)' in l and l.startswith('| '));self.assertIn('| assist |',line);p.write_text(s.replace(line,line.replace('| assist |','| play |')))
        with self.assertRaises(ValueError):self.route(root=r,mode='play')
    def test_registry_symlink(self):
        for name in ('SYSTEM-SUPPORT.md','SYSTEM-QUICKSTARTS.md','library/RULES-INDEX.json','library/RUNTIME-MANIFEST.json'):
            with self.subTest(file=name):
                r=self.fixture('heart-core');p=r/name;q=p.with_name('identical-copy');shutil.copy2(p,q);p.unlink();p.symlink_to(q)
                with self.assertRaises(ValueError):self.route(root=r)
    def test_quickstart_alteration_and_alias(self):
        for method in ('alter','alias'):
            r=self.fixture('heart-core');p=r/BY_ID['heart-core']['quickstart']['path'];self.assertEqual(self.route(root=r)['status'],'CONSISTENT')
            if method=='alter':p.write_bytes(p.read_bytes()+b'\nAltered')
            else:q=p.with_name('identical-copy');shutil.copy2(p,q);p.unlink();p.symlink_to(q)
            with self.assertRaises(ValueError):self.route(root=r)
    def test_setting_valid_base_version(self):
        for setting,(path,bases) in SETTING_GUIDES.items():
            for profile,versions in bases.items():
                for version in versions:
                    with self.subTest(setting=setting,profile=profile,version=version):
                        result=self.setting(setting,profile,version);self.assertEqual((result['status'],result['path'],result['profile']),('FOUND',path,profile));self.assertFalse(result['route_selected']);self.assertFalse(result['applied'])
    def test_setting_no_load_without_explicit_intent(self):
        # A missing repository proves that no local file is read in these cases.
        for flags in ({'gate_passed':False},{'scope_confirmed':False},{'intent':'ordinary'},{'intent':'reference'}):
            result=self.setting('eberron','dnd_2014','2014',root=ROOT/'nonexistent',**flags);self.assertEqual(result['status'],'NO_LOAD');self.assertNotIn('path',result)
    def test_setting_base_edition_version_mismatch(self):
        for setting,p,v,reason in [('eberron','dnd_2024','2014','version'),('journey-to-ragnarok','dnd_2024','core-2018','base'),('brancalonia','dnd_2014','2014','base'),('unknown','dnd_2014','2014','setting')]:
            result=self.setting(setting,p,v);self.assertEqual(result['reason'],reason);self.assertNotIn('path',result)
        self.assertEqual(self.setting('eberron','dnd_2014','2014',edition=BY_ID['dnd_2024']['edition'])['reason'],'edition')
    def test_setting_integrity(self):
        for method in ('alter','alias'):
            rel=SETTING_GUIDES['eberron'][0];r=self.fixture('dnd_2014',(rel,));p=r/rel
            self.assertEqual(self.setting('eberron','dnd_2014','2014',root=r)['status'],'FOUND')
            if method=='alter':p.write_bytes(p.read_bytes()+b'\nAltered')
            else:q=p.with_name('identical-copy');shutil.copy2(p,q);p.unlink();p.symlink_to(q)
            with self.assertRaises(ValueError):self.setting('eberron','dnd_2014','2014',root=r)
    def test_orc_notices_fields(self):
        for name in ('pathfinder-2e-remaster','breathless-2e'):
            t=(ROOT/'adapters'/name/'math/LICENSE-NOTICE.md').read_text()
            for token in ('TX 9-307-067','All warranties','Attribuzione proposta','Materiale riservato','Adapted Licensed Material'):
                self.assertIn(token,t)
    def test_no_preload(self):
        m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text());self.assertEqual(m['pre_gate'],['BOOTSTRAP.md']);self.assertEqual(m['fast_live_narrative'],['BOOTSTRAP.md'])
        for p,_ in SETTING_GUIDES.values():self.assertNotIn(p,m['post_gate_order'])
