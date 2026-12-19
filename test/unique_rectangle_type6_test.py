"""Type6 premises and direct native-warning refutations; never Type2/4/5 relabelling."""
from pathlib import Path
import json,copy,unittest,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as owner
FIXTURE=ROOT/'test/fixtures/unique_rectangle_type6.json'
class Type6(unittest.TestCase):
 def cases(self):return [x['example']for x in json.loads(FIXTURE.read_bytes())['cases']]
 def check(self,e):owner._rectangle6.validate(e,base=owner._intermediate,rectangle=owner._rectangle,unique_root=owner.unique_solution)
 def test_three_library_based_examples_all_targets_and_two_refutations(self):
  for e in self.cases():
   before=copy.deepcopy(e);self.check(e);self.assertEqual(e,before);self.assertEqual([b[0]for b in e['branches']],e['targets']);self.assertTrue(all(o['kind']=='uniqueness-contradiction'for o in e['branchOutcomes']));self.assertEqual(len(e['targets']),2)
 def test_only_diagonal_expanded_corners_and_type6_are_accepted(self):
  for mutate in [lambda p:p.__setitem__('type',5),lambda p:p.__setitem__('roofs',p['corners'][:2]),lambda p:p.__setitem__('boxes',[0,1]),lambda p:p.__setitem__('strongDigits',[True])]:
   e=self.cases()[0];mutate(e['pattern'])
   with self.assertRaises(ValueError):self.check(e)
 def test_strong_digit_must_be_the_actual_four_unit_digit(self):
  for e in self.cases():
   e['pattern']['strongDigits']=[next(d for d in e['pattern']['digits']if d not in e['pattern']['strongDigits'])]
   with self.assertRaises(ValueError):self.check(e)
 def test_target_copy_or_unique_premise_cannot_be_dropped(self):
  for mutate in [lambda e:e['targets'].pop(),lambda e:e['branches'].pop(),lambda e:e['coverage']['choices'].pop(),lambda e:e['uniquenessPremise'].__setitem__('solutionCount',True),lambda e:e['branchOutcomes'].__setitem__(0,{'kind':'valid'})]:
   e=self.cases()[0];mutate(e)
   with self.assertRaises(ValueError):self.check(e)
 def test_stories_require_exact_warning_groups_and_retained_notes(self):
  for n,e in enumerate(self.cases(),1):
   story=json.loads(FIXTURE.read_bytes())['cases'][n-1]['scenario'];check=lambda x:owner._rectangle6.validate_story(x,e,base=owner._intermediate,common=owner._stories,rectangle_stories=owner._rectangle_stories);check(story)
   for mutate in [lambda x:x['expected']['uniquenessWarnings'].pop(),lambda x:x['expected']['validSlots'].append(1),lambda x:x['expected']['notes'].pop(),lambda x:x['expected'].__setitem__('crowdedWarnings',[{'slot':1}])]:
    bad=copy.deepcopy(story);mutate(bad)
    with self.assertRaises(ValueError):check(bad)
 def test_wrong_forced_fill_gesture_cannot_pass(self):
  for n,e in enumerate(self.cases(),1):
   story=json.loads(FIXTURE.read_bytes())['cases'][n-1]['scenario'];f=next(f for f in story['frames']if f['do']=='tap'and f.get('count')==2);f['at']={'part':'cell','cell':[0,0]}
   with self.assertRaises((ValueError,StopIteration)):owner._rectangle6.validate_story(story,e,base=owner._intermediate,common=owner._stories,rectangle_stories=owner._rectangle_stories)
 def test_simpler_same_target_rejected_but_current_cases_pass(self):
  data=json.loads(FIXTURE.read_bytes())
  for e in self.cases():owner._rectangle6.require_suitable(e,suitability=owner._lesson_suitability)
  for e in data['simplerRejected']:
   # These are genuine UR6 proofs, but earlier deductions reach the same notes.
   self.check(e)
   with self.assertRaises(owner._lesson_suitability.SimplerTechniqueFound):owner._rectangle6.require_suitable(e,suitability=owner._lesson_suitability)
if __name__=='__main__':unittest.main()
