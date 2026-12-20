"""Basic SDC counting, one complete choice and the exact real-App story boundary."""
from pathlib import Path
from itertools import combinations,product
import unittest,json,copy,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as owner
FIXTURE=ROOT/'test/fixtures/sue_de_coq.json'
class Sue(unittest.TestCase):
 def cases(self):return json.loads(FIXTURE.read_bytes())['cases']
 def check(self,e):owner.PROOFS['sue-de-coq'](e)
 def story(self,data,e):owner._sue.validate_story(data,e,common=owner._stories,base=owner._intermediate)
 def test_three_actual_model_checked_cases_and_exact_complete_choices(self):
  for case in self.cases():
   e=case['example'];before=copy.deepcopy(e);self.check(e);self.assertEqual(e,before);self.assertEqual([x[0]for x in e['branches']],e['branchCoverage']['constraint']['choices']);self.assertTrue(all(x[0][1]!=5 for x in e['branches']));self.assertTrue(all(d!=5 for i,d in e['targets']));self.story(case['scenario'],e)
 def test_named_roles_counts_disjoint_pairs_and_types_are_mandatory(self):
  for change in [lambda p:p.__setitem__('kind','als-xz'),lambda p:p.__setitem__('intersection',p['intersection'][:1]),lambda p:p.__setitem__('lineCell',p['boxCell']),lambda p:p.__setitem__('lineDigits',p['boxDigits']),lambda p:p.__setitem__('box',True),lambda p:p['digits'].__setitem__(0,True),lambda p:p.__setitem__('residualDigits',[9])]:
   e=self.cases()[0]['example'];change(e['pattern'])
   with self.assertRaises(ValueError):self.check(e)
 def test_no_target_or_first_choice_can_be_trimmed_or_added(self):
  for change in [lambda e:e['targets'].pop(),lambda e:e['targets'].append([0,1]),lambda e:e['branches'].pop(),lambda e:e['branchCoverage']['constraint']['choices'].pop(),lambda e:e['branchCoverage']['constraint'].__setitem__('cell',80)]:
   e=self.cases()[0]['example'];change(e)
   with self.assertRaises(ValueError):self.check(e)
 def test_no_second_guess_even_if_the_choice_is_available(self):
  e=self.cases()[0]['example'];b=owner._intermediate;branch=next(x for x in e['branches']if len(x)>1);g=list(map(int,e['grid']));i,d=branch[0];g[i]=d;cs=b._candidates(g);forced=b._forced(g,cs);bad=next((i,d)for i in sorted(cs)for d in sorted(cs[i])if(i,d)not in forced);branch[1]=list(bad)
  with self.assertRaisesRegex(ValueError,'only actual singles'):self.check(e)
 def test_full_root_notes_fills_and_unobscured_result_frames(self):
  for case in self.cases():
   e=case['example'];original=case['scenario']
   for change in [lambda d:d['expected']['notes'].pop(),lambda d:d['expected']['fills'].pop(),lambda d:d['expected']['notes'][0].__setitem__(3,1),lambda d:d['expected']['fills'][0].__setitem__(0,False),lambda d:d['presentation']['trialFrames'].__setitem__(0,0),lambda d:d['expected']['slotFills'].pop()]:
    data=copy.deepcopy(original);change(data)
    with self.assertRaises(ValueError):self.story(data,e)
 def test_digit_symmetry_keeps_theorem_but_cannot_enable_a_five_wheel(self):
  e=self.cases()[2]['example'];swap=lambda d:5 if d==1 else 1 if d==5 else d;e['grid']=''.join(str(swap(int(d)))for d in e['grid']);p=e['pattern']
  for key in ['digits','lineDigits','boxDigits','residualDigits']:p[key]=sorted(swap(d)for d in p[key])
  e['targets']=[[i,swap(d)]for i,d in e['targets']];e['branches']=[[[i,swap(d)]for i,d in branch]for branch in e['branches']];e['branchCoverage']['constraint']['choices']=[[i,swap(d)]for i,d in e['branchCoverage']['constraint']['choices']];e['branchCoverage']['constraint']['choices'].sort();e['branches'].sort(key=lambda x:x[0]);e['labels']=sorted([[r,c,swap(d)]for r,c,d in e['labels']]);b=owner._intermediate;g=list(map(int,e['grid']));cs=b._candidates(g);targets,_,_=owner._sue.derive(p,cs,base=b);b._constraint_choice_branches(e,g,cs,targets)
  with self.assertRaisesRegex(ValueError,'Recording cannot'):self.check(e)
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
