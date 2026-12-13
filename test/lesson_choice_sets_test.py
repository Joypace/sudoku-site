from pathlib import Path
import json,sys,copy,unittest
HERE=Path(__file__).resolve().parent;SITE=(HERE.parent.parent/'sudoku-site')if HERE.name=='constraint-choice-set-correction'else HERE.parent
sys.path.insert(0,str(HERE if HERE.name=='constraint-choice-set-correction'else SITE/'tools'));sys.path.insert(0,str(SITE/'tools'))
import lesson_choice_sets as c
import intermediate_proofs as p
class CompleteChoiceSetTests(unittest.TestCase):
 def real(self):
  e=json.loads((SITE/'test/fixtures/turbot_suitability.json').read_bytes())['qualifiedExamples'][0]
  return p._candidates(list(map(int,e['grid'])))
 def test_user_turbot_column_four_pair_is_complete(self):
  starts=[[21,4],[75,4]];group={'kind':'unit-digit','unit':'column','unitIndex':3,'digit':4,'choices':starts};before=copy.deepcopy(group);self.assertTrue(c.validate(starts,group,self.real()));self.assertEqual(group,before)
 def test_previous_nonexclusive_outer_ends_are_not_a_choice_set(self):
  starts=[[21,4],[64,4]];group={'kind':'unit-digit','unit':'column','unitIndex':3,'digit':4,'choices':starts}
  with self.assertRaisesRegex(ValueError,'every alternative'):c.validate(starts,group,self.real())
 def test_omitted_injected_duplicate_reordered_and_numeric_alias_alternatives_reject(self):
  good=[[21,4],[75,4]];group={'kind':'unit-digit','unit':'column','unitIndex':3,'digit':4,'choices':good}
  for bad in [[[21,4]],[[21,4],[64,4],[75,4]],[[21,4],[21,4]],list(reversed(good)),[[21.0,4],[75,4]],[[21,True],[75,4]]]:
   with self.subTest(bad=bad),self.assertRaises(ValueError):c.validate(bad,group,self.real())
 def test_complete_cell_alternatives_and_all_three_unit_shapes(self):
  self.assertTrue(c.validate([[10,2],[10,8]],{'kind':'cell','cell':10,'choices':[[10,2],[10,8]]},{10:{2,8}}))
  for kind,n,cells in [('row',3,[27,35]),('column',3,[3,75]),('box',4,[30,50])]:
   starts=[[i,7]for i in cells];self.assertTrue(c.validate(starts,{'kind':'unit-digit','unit':kind,'unitIndex':n,'digit':7,'choices':starts},{i:{1,7}for i in cells}))
 def test_partial_cell_or_extra_constraint_fields_or_unit_alias_reject(self):
  with self.assertRaises(ValueError):c.validate([[10,2],[10,8]],{'kind':'cell','cell':10,'choices':[[10,2],[10,8]]},{10:{2,4,8}})
  group={'kind':'unit-digit','unit':'column','unitIndex':3,'digit':4,'choices':[[21,4],[75,4]]}
  for key,value in [('unitIndex',3.0),('unitIndex',True),('digit',True),('exclusive',False)]:
   bad=copy.deepcopy(group);bad[key]=value
   with self.assertRaises(ValueError):c.validate(group['choices'],bad,self.real())
if __name__=='__main__':unittest.main()
