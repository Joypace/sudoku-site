"""The opposite corner is refuted directly; no UR6 pattern relabelling."""
from pathlib import Path
import unittest,json,copy,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as owner
FIXTURE=ROOT/'test/fixtures/hidden_rectangle.json'
class HiddenRectangle(unittest.TestCase):
 def cases(self):return json.loads(FIXTURE.read_bytes())['cases']
 def check(self,e):owner.PROOFS['hidden-rectangle'](e)
 def test_three_library_examples_have_only_the_direct_refutation(self):
  for case in self.cases():
   e=case['example'];before=copy.deepcopy(e);self.check(e);owner._lesson_suitability.require_rectangle_suitable(e,'Hidden Rectangle');self.assertEqual(e,before);self.assertEqual(len(e['targets']),1);self.assertEqual([br[0]for br in e['branches']],e['targets']);self.assertEqual(len(e['frames']),6)
 def test_one_pair_corner_and_three_expanded_corners_not_other_ur_types(self):
  for mutate in [lambda p:p.__setitem__('kind','unique-rectangle-type-6'),lambda p:p.__setitem__('pairCell',p['opposite']),lambda p:p.__setitem__('opposite',p['pairCell']),lambda p:p.__setitem__('boxes',[0,1]),lambda p:p.__setitem__('strongDigit',True),lambda p:p.__setitem__('opposite',float(p['opposite']))]:
   e=self.cases()[0]['example'];mutate(e['pattern'])
   with self.assertRaises(ValueError):self.check(e)
  e=self.cases()[0]['example'];p=e['pattern'];cs=owner._intermediate._candidates(list(map(int,e['grid'])));other=next(i for i in p['corners']if i not in[p['pairCell'],p['opposite']]);cs[other]=set(p['digits'])
  with self.assertRaisesRegex(ValueError,'three expanded'):owner._hidden_rectangle.derive(p,cs,base=owner._intermediate,rectangle=owner._rectangle)
 def test_both_opposite_corner_units_must_confine_the_same_digit(self):
  for case in self.cases():
   e=case['example'];p=e['pattern'];b=owner._intermediate
   for u in [p['opposite']//9,9+p['opposite']%9]:
    cs=b._candidates(list(map(int,e['grid'])));i=next(i for i in b.UNITS[u]if i in cs and i not in p['corners']);cs[i]=cs[i]|{p['strongDigit']}
    with self.assertRaisesRegex(ValueError,'BOTH'):owner._hidden_rectangle.derive(p,cs,base=b,rectangle=owner._rectangle)
 def test_actual_other_digit_target_and_copy_cannot_be_changed(self):
  for mutate in [lambda e:e['targets'].clear(),lambda e:e['targets'][0].__setitem__(1,e['pattern']['strongDigit']),lambda e:e['pattern'].__setitem__('eliminatedDigit',e['pattern']['strongDigit']),lambda e:e['branches'][0][0].__setitem__(1,e['pattern']['strongDigit']),lambda e:e['coverage']['choices'].clear(),lambda e:e['uniquenessPremise'].__setitem__('solutionCount',True)]:
   e=self.cases()[0]['example'];mutate(e)
   with self.assertRaises(ValueError):self.check(e)
 def test_unit_frames_and_relevant_digit_marks_cannot_be_omitted(self):
  for key in ['frames','labels']:
   e=self.cases()[0]['example'];e[key].pop()
   with self.assertRaises(ValueError):self.check(e)
 def test_story_keeps_notes_and_finishes_at_exact_swap_warning(self):
  for case in self.cases():
   e=case['example'];story=case['scenario'];check=lambda data:owner._hidden_rectangle.validate_story(data,e,base=owner._intermediate,common=owner._stories,rectangle_stories=owner._rectangle_stories);check(story)
   for mutate in [lambda d:d['expected']['uniquenessWarnings'].clear(),lambda d:d['expected']['notes'].pop(),lambda d:d['expected']['validSlots'].append(1),lambda d:d['expected'].__setitem__('crowdedWarnings',[{'slot':1}])]:
    bad=copy.deepcopy(story);mutate(bad)
    with self.assertRaises(ValueError):check(bad)
if __name__=='__main__':unittest.main()
