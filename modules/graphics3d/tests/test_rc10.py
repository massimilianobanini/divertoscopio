import copy,json,subprocess,unittest
from pathlib import Path
from test_bridge import view
from pee_bridge import convert,exchange,digest,export_authorized,publish_authorized
from test_tactical_real import scene,pv,js_apply,commit
class RC10(unittest.TestCase):
 def test_props(self):
  root=Path(__file__).resolve().parents[1];types=json.loads((root/'governance/rc10-kit.json').read_text())['types'];a=view();entities=[dict(id=t,type=t,at=[0,0,0],label=t,description='Osservato',memory=False,owned=False,facing=90,offset=[0,0],state='',variant={'visual_scale':.8,'color':'#445566'}) for t in types];out=convert(a,'demo',narrative_entities=entities);self.assertEqual(len(out['entities']),16)
  subprocess.run(['node','-e',f'const S=require({json.dumps(str(root/"src/state.js"))});S.normalize(JSON.parse(require("fs").readFileSync(0,"utf8")));'],input=json.dumps(out),text=True,check=True)
 def test_appearance_synthetic(self):
  a=view();a['actors'].append(dict(at=[0,0,0],z=0,label='Osservato',footprint=[[0,0]],visibility='visible_at_last_observation'));aid='known-'+digest('Osservato');mapping={'hero':{'type':'civilian','variant':{'robe':True}},aid:{'type':'goblin','variant':{'color':'#556677'}}};out=convert(a,'demo',actor_appearances=mapping);self.assertEqual({e['id']:e['type'] for e in out['entities']},{'hero':'civilian',aid:'goblin'});self.assertTrue(next(e for e in out['entities'] if e['id']=='hero')['owned']);self.assertEqual({e['type'] for e in convert(a,'demo',actor_appearances={})['entities']},{'marker'});self.assertEqual(convert(a,'demo')['entities'][0]['type'],'hero')
  for invalid in [{'PRIVATE_HERO':{'type':'hero'}},{'hero':{'type':'chest'}},{'hero':{'type':[]}},{'hero':{'type':'goblin','variant':{'base':True}}},{'hero':{'type':'guard','at':[1,1,1]}},{'hero':{'type':'guard','variant':{'visual_scale':False}}}]:
   with self.assertRaises(ValueError):convert(a,'demo',actor_appearances=invalid)
  a['actors'][1]['visibility']='memory'
  with self.assertRaises(ValueError):convert(a,'demo',actor_appearances=mapping)
 def test_appearance_delta_real(self):
  s=scene();a=pv(s);old={'hero':{'type':'civilian'}};new={'hero':{'type':'guard','variant':{'equipment':'staff','color':'#335577'}}};before=convert(a,'demo',actor_appearances=old);after=export_authorized(s,'PRIVATE_HERO','demo',master=True,actor_appearances=new);d=exchange(a,a,'demo','appearance',previous_appearances=old,current_appearances=new);self.assertEqual(len(d['ops']),1);self.assertEqual(d['ops'][0]['id'],'hero');js_apply(before,d,after);self.assertNotIn('PRIVATE_',json.dumps(after));self.assertNotIn('Nemico segreto QA',json.dumps(after));self.assertEqual(next(e for e in after['entities'] if e['owned'])['at'],next(e for e in before['entities'] if e['owned'])['at'])
 def test_edge_materials(self):
  a=view();w=convert(a,'demo')['edges'][0];eid=w['id'];out=convert(a,'demo',edge_materials={eid:'wood'});self.assertEqual(out['edges'][0],{**w,'material':'wood'});d=exchange(a,a,'demo','edge',previous_edge_materials={eid:'stone'},current_edge_materials={eid:'wood'});self.assertEqual(len(d['ops']),1);js_apply(convert(a,'demo',edge_materials={eid:'stone'}),d,out)
  for bad in [{'unknown':'wood'},{eid:'arbitrary'},[]]:
   with self.assertRaises(ValueError):convert(a,'demo',edge_materials=bad)
  a['walls'][0]['open']=True
  with self.assertRaises(ValueError):convert(a,'demo',edge_materials={eid:'wood'})
if __name__=='__main__':unittest.main()
