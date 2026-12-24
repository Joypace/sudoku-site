"""Independent existing-rule boundaries and finite local counting checks, not native qualification."""
from pathlib import Path
from itertools import product,combinations
import sys,json,unittest
SITE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(SITE/'tools'))
import intermediate_proofs as b
import validate_lessons as owner
d=owner._expert_prior
class EarlierRules(unittest.TestCase):
 def example(self,slug):return next(e for e in json.loads((SITE/'learn'/slug/'examples.json').read_bytes()) if 'targets' in e)
 def test_regular_and_sashimi_fish_match_existing_profiles_and_local_assignments(self):
  for slug in ['finned-x-wing','finned-swordfish','finned-jellyfish','sashimi-x-wing','sashimi-swordfish','sashimi-jellyfish']:
   e=self.example(slug);p=e['pattern'];cs=b._candidates(list(map(int,e['grid'])));found=[w for w in d.fish(cs)if w['technique']==slug and w['digits']==[p['digit']]and w['baseUnits']==sorted(p['bases'])and w['coverUnits']==sorted(p['covers'])and w['orientation']==p['orientation']];self.assertEqual(len(found),1,slug);w=found[0];self.assertEqual(set(map(tuple,w['eliminations'])),set(map(tuple,e['targets'])))
   axis=(lambda i:i//9)if p['orientation']=='rows'else(lambda i:i%9);positions=[[i for i in cs if axis(i)==r and p['digit']in cs[i]]for r in p['bases']];valid=[v for v in product(*positions)if all(j not in b.PEERS[i]for i,j in combinations(v,2))];self.assertTrue(valid)
   for i,_ in w['eliminations']:self.assertTrue(all(any(j in b.PEERS[i]for j in v)for v in valid))
 def test_existing_coloring_and_remote_pair_targets_are_recognized(self):
  for slug in ['simple-coloring','multi-coloring','remote-pairs']:
   e=self.example(slug);cs=b._candidates(list(map(int,e['grid'])));gen=d.remote(cs)if slug=='remote-pairs'else d.colors_and_turbot(cs);targets=set().union(*(set(map(tuple,w['eliminations']))for w in gen if w['technique']==slug));self.assertLessEqual(set(map(tuple,e['targets'])),targets,slug)
 def test_existing_uniqueness_profile_targets_are_recognized(self):
  for slug in ['unique-rectangle','unique-rectangle-type-2','unique-rectangle-type-3','unique-rectangle-type-4','unique-rectangle-type-6','hidden-rectangle','bug-plus-one']:
   e=self.example(slug);g=list(map(int,e['grid']));cs=b._candidates(g);targets=set().union(*(set(map(tuple,w['eliminations']))for w in d.rectangles(g,cs)if w['technique']==slug));self.assertLessEqual(set(map(tuple,e['targets'])),targets,slug)
 def test_ur3_partner_limits_eliminations_to_the_house_it_really_shares(self):
  cs={18:{1,3,4},19:{3,4,9},54:{3,4},55:{3,4},11:{1,9},20:{1,2,9},21:{1,2,9}};wanted={18,19,54,55,11};matches=[w for w in d.rectangles([0]*81,cs)if w['technique']=='unique-rectangle-type-3'and set(w['cells'])==wanted];self.assertTrue(matches)
  for w in matches:self.assertEqual(set(map(tuple,w['eliminations'])),{(20,1),(20,9)})
 def test_own_rule_is_ignored_but_is_a_prerequisite_for_later_chains(self):
  fixture=json.loads((SITE/'test/fixtures/sue_de_coq.json').read_bytes());e=fixture['cases'][0]['example'];catalogue=json.loads((SITE/'learn/curriculum.json').read_bytes());self.assertEqual(d.audit(e,catalogue=catalogue,unique_root=owner.unique_solution,technique='sue-de-coq')['state'],'PASS');later=d.audit(e,catalogue=catalogue,unique_root=owner.unique_solution,technique='x-chain');self.assertEqual(later['state'],'REJECT');self.assertEqual(later['witness']['technique'],'sue-de-coq')
 def test_malformed_targets_fail_before_original_root_callback(self):
  from unittest.mock import Mock
  catalogue=json.loads((SITE/'learn/curriculum.json').read_bytes())
  for e in [{'grid':'0'*81,'targets':[]},{'grid':'0'*81,'targets':[[True,1]]},{'grid':False,'targets':[[0,1]]},{'grid':'0'*81,'targets':[[0,1],[0,1]]}]:
   check=Mock()
   with self.assertRaises(ValueError):d.audit(e,catalogue=catalogue,unique_root=check)
   check.assert_not_called()
 def test_public_import_has_no_ambient_tools_or_private_directory_dependency(self):
  import subprocess
  code="import importlib.util; p="+repr(str(SITE/'tools/validate_lessons.py'))+"; s=importlib.util.spec_from_file_location('isolated_public_owner',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); assert 'sue-de-coq' in m.PROOFS"
  r=subprocess.run([sys.executable,'-I','-B','-c',code],capture_output=True,text=True,timeout=10);self.assertEqual(r.returncode,0,r.stderr)
 def test_x_chain_is_ignored_for_itself_but_precedes_xy_chain(self):
  e=json.loads((SITE/'test/fixtures/x_chain.json').read_bytes())['cases'][0]['example'];catalogue=json.loads((SITE/'learn/curriculum.json').read_bytes());self.assertEqual(d.audit(e,catalogue=catalogue,unique_root=owner.unique_solution,technique='x-chain')['state'],'PASS');later=d.audit(e,catalogue=catalogue,unique_root=owner.unique_solution,technique='xy-chain');self.assertEqual(later['state'],'REJECT');self.assertEqual(later['witness']['technique'],'x-chain')
if __name__=='__main__':unittest.main()
