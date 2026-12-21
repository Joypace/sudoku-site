"""Bivalue-chain proof and real motion boundary; not native qualification."""
from pathlib import Path
from itertools import product
import sys,json,copy,time,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as owner
b=owner._intermediate;x=owner._xychain
class XYChain(unittest.TestCase):
 def cases(self):return json.loads((ROOT/'test/fixtures/xy_chain.json').read_bytes())['cases']
 def test_actual_core_examples_are_immutable_and_story_matches_every_fill(self):
  for case in self.cases():
   e=case['example'];before=copy.deepcopy(e);x.validate(e,base=b);self.assertEqual(e,before);x.validate_story(case['scenario'],e,common=owner._stories,base=b,valid_copy=owner._sue)
 def test_endpoint_claim_for_all_assignments_allowed_by_the_link_premises(self):
  for case in self.cases():
   p=case['example']['pattern'];values=p['values'];valid=[a for a in product(*[values[k:k+2]for k in range(len(p['cells']))])if all(not(a[k]==a[k+1]==values[k+1])for k in range(len(a)-1))];self.assertTrue(valid);self.assertTrue(all(a[0]==p['digit']or a[-1]==p['digit']for a in valid))
 def test_reject_short_wing_invented_values_units_or_partial_choices(self):
  changes=[lambda e:e['pattern'].__setitem__('cells',e['pattern']['cells'][:3]),lambda e:e['pattern']['values'].__setitem__(1,e['pattern']['values'][0]),lambda e:e['pattern']['links'][0].__setitem__('unitIndex',8),lambda e:e['targets'].pop(),lambda e:e['branchCoverage']['constraint']['choices'].pop(),lambda e:e['branches'][0].append(e['branches'][0][0]),lambda e:e.__setitem__('slug','x-chain')]
  for change in changes:
   e=copy.deepcopy(self.cases()[0]['example']);change(e)
   with self.assertRaises(ValueError):x.validate(e,base=b)
 def test_story_rejects_unrecorded_copy_fill_and_missing_root_notes(self):
  c=self.cases()[0]
  for change in [lambda d:d['expected']['slotFills'].pop(),lambda d:d['expected']['notes'].pop()]:
   bad=copy.deepcopy(c['scenario']);change(bad)
   with self.assertRaises(ValueError):x.validate_story(bad,c['example'],common=owner._stories,base=b,valid_copy=owner._sue)
 def test_own_rule_is_ignored_but_precedes_aic(self):
  e=self.cases()[0]['example'];catalogue=json.loads((ROOT/'learn/curriculum.json').read_bytes());prior=owner._expert_prior;self.assertEqual(prior.audit(e,catalogue=catalogue,unique_root=owner.unique_solution,technique='xy-chain')['state'],'PASS');later=prior.audit(e,catalogue=catalogue,unique_root=owner.unique_solution,technique='aic');self.assertEqual(later['state'],'REJECT');self.assertEqual(later['witness']['technique'],'xy-chain')
 def test_digit_five_is_a_mathematical_rule_but_not_a_gesture_recipe(self):
  e=copy.deepcopy(self.cases()[0]['example']);old=e['pattern']['digit'];swap=lambda v:5 if v==old else old if v==5 else v;e['grid']=''.join(str(swap(int(v)))for v in e['grid']);e['pattern']['digit']=5;e['pattern']['values']=list(map(swap,e['pattern']['values']));e['targets']=[[i,swap(v)]for i,v in e['targets']];cs=b._candidates(list(map(int,e['grid'])));targets,_,_=x.derive(e['pattern'],cs,base=b);self.assertEqual(targets,set(map(tuple,e['targets'])));self.assertTrue(any(set(map(tuple,e['targets']))<=v['targets']for v in x.earlier_deductions(cs,base=b,deadline=time.monotonic()+5)));e['branches']=[[[i,swap(v)]for i,v in branch]for branch in e['branches']]
  with self.assertRaisesRegex(ValueError,'Recording cannot'):x.recording_limits(e,base=b)
 def test_earlier_chain_continues_after_intermediate_focus(self):
  cs={0:{1,2},9:{1,2},10:{1,3},13:{3,4},22:{1,4},4:{1,5,6}}
  self.assertTrue(any((4,1)in row['targets']for row in x.earlier_deductions(cs,base=b,deadline=time.monotonic()+2)))
  with self.assertRaises(TimeoutError):list(x.earlier_deductions(cs,base=b,deadline=time.monotonic()-1))
if __name__=='__main__':unittest.main()

