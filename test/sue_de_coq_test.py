"""Basic counting still feeds earlier-rule audits; public Sue requires pair tests."""
from pathlib import Path
from itertools import combinations,product
import unittest,json,copy,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as owner
class Sue(unittest.TestCase):
 def test_public_owner_accepts_new_pair_tests_and_rejects_every_retired_recipe(self):
  for c in json.loads((ROOT/'test/fixtures/sue_de_coq_idea.json').read_bytes())['cases']:owner.PROOFS['sue-de-coq'](c['example'])
  for c in json.loads((ROOT/'test/fixtures/sue_de_coq.json').read_bytes())['cases']:
   with self.assertRaises(ValueError):owner.PROOFS['sue-de-coq'](c['example'])
 def test_mathematical_roles_pairs_counts_and_types_remain_strict(self):
  original=json.loads((ROOT/'test/fixtures/sue_de_coq_idea.json').read_bytes())['cases'][0]['example'];b=owner._intermediate;cs=b._candidates(list(map(int,original['grid'])))
  for change in [lambda p:p.__setitem__('kind','als-xz'),lambda p:p.__setitem__('intersection',p['intersection'][:1]),lambda p:p.__setitem__('lineCell',p['boxCell']),lambda p:p.__setitem__('lineDigits',p['boxDigits']),lambda p:p.__setitem__('box',True),lambda p:p['digits'].__setitem__(0,True),lambda p:p.__setitem__('residualDigits',[9])]:
   p=copy.deepcopy(original['pattern']);change(p)
   with self.assertRaises(ValueError):owner._sue.derive(p,cs,base=b)
 def test_counting_formula_agrees_with_every_local_assignment(self):
  b=owner._intermediate
  for cs,n in [({0:{1,2,3},1:{2,3,4},6:{1,4},9:{2,3},3:{1,4,7},10:{2,3,7}},2),({0:{1,2,3},1:{2,3,4},2:{1,4,6},6:{1,4},9:{2,3},3:{1,4,6,7},10:{2,3,6,7}},3)]:
   found=[x for x in owner._sue.enumerate_patterns(cs,base=b)if len(x[0]['intersection'])==n and x[0]['lineCell']==6 and x[0]['boxCell']==9];self.assertTrue(found)
   for p,targets,_,_ in found:
    cells=sorted([*p['intersection'],p['lineCell'],p['boxCell']]);assignments=[]
    for values in product(*(cs[i]for i in cells)):
     a=dict(zip(cells,values))
     if not any(a[i]==a[j]and j in b.PEERS[i]for i,j in combinations(cells,2)):assignments.append(a)
    self.assertTrue(assignments)
    for i,d in targets:self.assertTrue(all(any(a[j]==d and j in b.PEERS[i]for j in cells)for a in assignments))
if __name__=='__main__':unittest.main()
