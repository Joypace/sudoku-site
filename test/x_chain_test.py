"""Queued X proof conformance only; no product files are installed by this test."""
from pathlib import Path
from itertools import product
import sys,importlib.util,json,copy,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as owner
b=owner._intermediate
x=owner._xchain
class XChain(unittest.TestCase):
 def cases(self):return [c['example']for c in json.loads((ROOT/'test/fixtures/x_chain.json').read_bytes())['cases']]
 def test_all_three_actual_core_cases_match_the_strict_owner(self):
  for e in self.cases():before=copy.deepcopy(e);x.validate(e,base=b);self.assertEqual(e,before)
 def test_never_relabel_short_turbot_or_invent_conjugate_units(self):
  for change in [lambda p:p.__setitem__('kind','turbot-fish'),lambda p:p.__setitem__('nodes',p['nodes'][:4]),lambda p:p['strongUnits'][0].__setitem__('unitIndex',(p['strongUnits'][0]['unitIndex']+1)%9),lambda p:p['weakUnits'][0].__setitem__('unit','invalid'),lambda p:p.__setitem__('digit',True)]:
   e=self.cases()[0];change(e['pattern'])
   with self.assertRaises(ValueError):x.validate(e,base=b)
 def test_no_target_or_complete_unit_choice_can_be_trimmed(self):
  for change in [lambda e:e['targets'].clear(),lambda e:e['branches'].pop(),lambda e:e['branchCoverage']['constraint']['choices'].pop(),lambda e:e['labels'].pop()]:
   e=self.cases()[0];change(e)
   with self.assertRaises(ValueError):x.validate(e,base=b)
 def test_endpoint_rule_for_every_boolean_assignment(self):
  for n in [6,8,10]:
   valid=[v for v in product([False,True],repeat=n)if all(v[k]!=v[k+1]for k in range(0,n,2))and all(not(v[k]and v[k+1])for k in range(1,n-1,2))];self.assertTrue(valid);self.assertTrue(all(v[0]or v[-1]for v in valid))
 def test_five_remains_a_valid_theorem_but_is_not_a_recording_recipe(self):
  e=self.cases()[0];old=e['pattern']['digit'];swap=lambda v:5 if v==old else old if v==5 else v;e['grid']=''.join(str(swap(int(v)))for v in e['grid']);e['pattern']['digit']=5;e['targets']=[[i,swap(v)]for i,v in e['targets']];e['branches']=[[[i,swap(v)]for i,v in a]for a in e['branches']];e['branchCoverage']['constraint']['digit']=5;e['branchCoverage']['constraint']['choices']=[[i,swap(v)]for i,v in e['branchCoverage']['constraint']['choices']];e['labels']=[[r,c,swap(v)]for r,c,v in e['labels']];g=list(map(int,e['grid']));cs=b._candidates(g);targets,_,_=x.derive(e['pattern'],cs,base=b);b._constraint_choice_branches(e,g,cs,targets)
  with self.assertRaisesRegex(ValueError,'Recording cannot'):x.validate(e,base=b)
 def test_all_root_notes_and_original_fills_are_checked_in_each_story(self):
  for case in json.loads((ROOT/'test/fixtures/x_chain.json').read_bytes())['cases']:
   e=case['example'];data=case['scenario'];check=lambda value:owner._xchain.validate_story(value,e,common=owner._stories,base=b,valid_copy=owner._sue);check(data)
   for change in [lambda d:d['expected']['notes'].pop(),lambda d:d['expected']['fills'].pop(),lambda d:d['presentation']['trialFrames'].__setitem__(0,0)]:
    bad=copy.deepcopy(data);change(bad)
    with self.assertRaises(ValueError):check(bad)
 def test_copy_caption_does_not_claim_two_cells_are_one_cell(self):
  for case in json.loads((ROOT/'test/fixtures/x_chain.json').read_bytes())['cases']:
   data=copy.deepcopy(case['scenario'])
   for cue in data['presentation']['captions']:
    if cue.get('text')=='Copy the original to test one of the two starting places.':
     cue['text']='Copy the original to test one of this cell’s choices.';break
   with self.assertRaisesRegex(ValueError,'two starting places'):
    owner._xchain.validate_story(data,case['example'],common=owner._stories,base=b,valid_copy=owner._sue)
if __name__=='__main__':unittest.main()

