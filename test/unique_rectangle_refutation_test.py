"""Unique Rectangle lessons refute each target note on its own copy.

A copy places one target note, makes only forced fills plus at most one corner
fill once every open corner holds just the swap pair, and ends in the
exchangeable rectangle the native board warns about. Checked on the published
examples of the basic lesson, Type 2 and Type 3.
"""
from pathlib import Path
import copy,importlib.util,json,unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('ur_refutation_lessons',ROOT/'tools/validate_lessons.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
SLUGS=['unique-rectangle','unique-rectangle-type-2','unique-rectangle-type-3']

def examples(slug):return json.loads((ROOT/'learn'/slug/'examples.json').read_text())
def story(slug,n):return json.loads((ROOT/'learn'/slug/f'example-{n}.json').read_text())
def check_story(slug,data,e):
    if slug=='unique-rectangle':p._rectangle_stories.validate_story(data,e,p._stories,p._intermediate,p.require)
    elif slug.endswith('2'):p._rectangle2.validate_story(data,e,common=p._stories,base=p._intermediate,rectangle_stories=p._rectangle_stories)
    else:p._rectangle3.validate_story(data,e,common=p._stories,base=p._intermediate,rectangle_stories=p._rectangle_stories)
def corner_fill(e):
    """(copy, step) of the first unforced corner fill, or None."""
    found=p._rectangle_stories._corner_fills(e,p._intermediate)
    return found[0] if found else None

class RefutationProofs(unittest.TestCase):
    def test_every_published_example_refutes_each_target_on_its_own_copy(self):
        for slug in SLUGS:
            for e in examples(slug):
                with self.subTest(slug=slug,example=e['id']):
                    p.PROOFS[slug](copy.deepcopy(e))
                    self.assertEqual(e['proofMode'],'independent-uniqueness-refutations')
                    self.assertEqual([b[0] for b in e['branches']],sorted(e['targets']))
                    self.assertTrue(all(o['kind']=='uniqueness-contradiction' for o in e['branchOutcomes']))

    def test_missing_extra_or_foreign_copies_are_rejected(self):
        for slug in SLUGS:
            e0=examples(slug)[0]
            mutations={
              'missing-copy':lambda e:(e['branches'].pop(),e['branchOutcomes'].pop()),
              'old-proof-mode':lambda e:e.__setitem__('proofMode','uniqueness-disjunction'),
              'coverage-missing':lambda e:e['coverage']['choices'].pop(),
              'valid-outcome':lambda e:e['branchOutcomes'].__setitem__(0,{'kind':'valid'}),
              'founder-not-target':lambda e:e['branches'][0].__setitem__(0,next([c,d] for c in e['pattern']['corners'] for d in e['pattern']['digits'] if [c,d] not in e['targets'])),
              'unfinished-swap':lambda e:e['branches'][0].pop(),
            }
            for name,mutate in mutations.items():
                e=copy.deepcopy(e0);mutate(e)
                with self.subTest(slug=slug,mutation=name),self.assertRaises(ValueError):p.PROOFS[slug](e)

    def test_corner_fill_only_once_and_only_when_corners_hold_just_the_pair(self):
        type2=examples('unique-rectangle-type-2')[0];k,n=corner_fill(type2)
        e=copy.deepcopy(type2);i,d=e['branches'][k][n]
        free=next(j for j in range(81) if e['grid'][j]=='0' and j not in e['pattern']['corners'] and all(j!=q[0] for q in e['branches'][k]))
        cs=p._intermediate._candidates(list(map(int,e['grid'])))
        e['branches'][k].insert(1,[free,sorted(cs[free])[0]])  # an unforced fill outside the corners
        with self.assertRaises(ValueError):p.PROOFS['unique-rectangle-type-2'](e)
        type3=examples('unique-rectangle-type-3')[0];k,n=corner_fill(type3)
        e=copy.deepcopy(type3);branch=e['branches'][k]
        branch.insert(1,branch.pop(n))  # corner fill before the partner removes the extra
        with self.assertRaisesRegex(ValueError,'Only one corner fill'):p.PROOFS['unique-rectangle-type-3'](e)
        e=copy.deepcopy(type3);partner=e['pattern']['partner'];branch=e['branches'][0]
        branch[:]=[q for q in branch if q[0]!=partner]  # skip the forced partner entirely
        with self.assertRaises(ValueError):p.PROOFS['unique-rectangle-type-3'](e)

class RefutationStories(unittest.TestCase):
    def test_every_published_story_shows_one_warning_copy_per_target(self):
        for slug in SLUGS:
            for n,e in enumerate(examples(slug),1):
                data=story(slug,n)
                with self.subTest(slug=slug,example=n):
                    check_story(slug,data,e)
                    self.assertEqual(data['expected']['validSlots'],[0])
                    self.assertEqual(data['expected']['uniquenessWarnings'],[{'slot':s,'cells':e['pattern']['corners']} for s in range(1,len(e['branches'])+1)])

    def test_story_must_not_claim_valid_copies_or_drop_a_warning(self):
        for slug in SLUGS:
            e=examples(slug)[0]
            for name,mutate in {'valid-copy':lambda d:d['expected']['validSlots'].append(1),
                                'missing-warning':lambda d:d['expected']['uniquenessWarnings'].pop(),
                                'extra-board':lambda d:d['expected'].__setitem__('boards',d['expected']['boards']+1)}.items():
                data=story(slug,1);mutate(data)
                with self.subTest(slug=slug,mutation=name),self.assertRaises(ValueError):check_story(slug,data,e)

    def test_corner_fill_gesture_must_pick_its_own_digit(self):
        for slug in ['unique-rectangle-type-2','unique-rectangle-type-3']:
            e=examples(slug)[0];k,n=corner_fill(e);i,d=e['branches'][k][n]
            data=story(slug,1)
            ready=[f for f in data['frames'] if f['do']=='ready' and f.get('digit')==d]
            self.assertTrue(ready)
            for f in data['frames']:
                if f['do']=='ready' and f.get('digit')==d:f['digit']=e['pattern']['digits'][0] if d!=e['pattern']['digits'][0] else e['pattern']['digits'][1]
            with self.subTest(slug=slug),self.assertRaises((ValueError,StopIteration)):check_story(slug,data,e)

    def test_type2_and_type3_keep_retained_notes_on_the_original(self):
        for slug in ['unique-rectangle-type-2','unique-rectangle-type-3']:
            e=examples(slug)[0];data=story(slug,1);data['expected']['notes'].pop()
            with self.subTest(slug=slug),self.assertRaisesRegex(ValueError,'retain the other pattern notes'):check_story(slug,data,e)

if __name__=='__main__':unittest.main()
