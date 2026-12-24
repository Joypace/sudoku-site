"""Multi-coloring and BUG+1 must demonstrate the technique's own reason."""
from pathlib import Path
import copy,json,sys,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as v

def lesson(slug):
 folder=ROOT/'learn'/slug
 for e in json.loads((folder/'examples.json').read_bytes()):
  yield {**e,'slug':slug},json.loads((folder/(e['id']+'.json')).read_bytes())

def story(data,e):v._ideas.validate_story(data,e,base=v._intermediate,prior=v._expert_prior)

class IdeaLessons(unittest.TestCase):
 def test_published_cases_and_animations_agree(self):
  for slug in ('multi-coloring','bug-plus-one'):
   for e,data in lesson(slug):
    with self.subTest(slug=slug,id=e['id']):v.PROOFS[slug](e);story(data,e)
 def test_changed_animation_is_rejected(self):
  for slug in ('multi-coloring','bug-plus-one'):
   e,data=next(lesson(slug))
   for change in (lambda d:d['frames'].pop(),lambda d:d['expected']['slotFills'].pop(),lambda d:d['setup'].append({}),lambda d:d['presentation']['captions'].pop(0)):
    d=copy.deepcopy(data);change(d)
    with self.subTest(slug=slug),self.assertRaises(ValueError):story(d,e)
 def test_practice_board_is_labelled_as_a_different_two_answer_puzzle(self):
  e,data=next(lesson('bug-plus-one'))
  self.assertEqual(len(e['completions']),2)
  self.assertIn('DIFFERENT',data['presentation']['captions'][0]['text'])
  self.assertIn('different puzzle',(ROOT/'learn/bug-plus-one/index.html').read_text())
 def test_real_bug_copies_place_only_the_odd_digit(self):
  for e,data in list(lesson('bug-plus-one'))[1:]:
   odd,d=e['pattern']['cell'],e['pattern']['digit']
   self.assertEqual(data['expected']['slotFills'],[[1,odd//9,odd%9,d]])
if __name__=='__main__':unittest.main()
