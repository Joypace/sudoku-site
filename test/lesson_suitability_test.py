"""Teaching-example admission: same-target shortcuts, not puzzle rating."""
import copy,json,unittest
from pathlib import Path
import importlib.util,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lesson_suitability as a
import validate_lessons as owner
HERE=Path(__file__).resolve().parent

class SuitabilityTests(unittest.TestCase):
 def test_all_three_old_skyscrapers_rejected_with_independent_pointing_proof(self):
  for e in json.loads((HERE/'fixtures/simpler_skyscrapers.json').read_bytes()):
   with self.subTest(targets=e['targets']):
    with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_skyscraper_suitable(e)
    w=caught.exception.witness;self.assertEqual(w['technique'],'pointing');self.assertTrue(set(map(tuple,w['matchingTargets']))&set(map(tuple,e['targets'])))
    line=w['otherUnit'];owner.pointing({'grid':e['grid'],'boxIndex':w['unit']-18,'line':'row'if line<9 else'column','lineIndex':line%9,'digit':w['digits'][0],'positions':w['cells'],'targets':[i for i,d in w['eliminations']]})
 def test_replacements_keep_complete_targets_and_pass_all_preceding_rules(self):
  data=json.loads((HERE/'fixtures/pure_skyscraper_candidates.json').read_bytes())
  self.assertEqual(len(data['examples']),3)
  for row in data['examples']:
   e=copy.deepcopy(row['example']);owner.PROOFS['skyscraper'](e);before=copy.deepcopy(e);r=a.require_skyscraper_suitable(e)
   self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming']);self.assertEqual(len(r['checkedRules']),12);self.assertEqual(e,before)
 def test_same_digit_elsewhere_is_not_the_advertised_elimination(self):
  row=json.loads((HERE/'fixtures/pure_skyscraper_candidates.json').read_bytes())['examples'][0]
  e=copy.deepcopy(row['example']);r=a.require_skyscraper_suitable(e)
  self.assertTrue(r['steps']) # Easier moves elsewhere do not disqualify this target.
  targets=set(map(tuple,e['targets']));self.assertTrue(all(not(targets&set(map(tuple,w['eliminations'])))for w in r['steps']))
 def test_raw_target_types_are_checked_before_deduplication(self):
  original=json.loads((HERE/'fixtures/pure_skyscraper_candidates.json').read_bytes())['examples'][0]['example']
  for raw in [lambda q:[q,[q[0],float(q[1])]],lambda q:[q,[float(q[0]),q[1]]],lambda q:[q,list(q)],lambda q:[[q[0],True]]]:
   e=copy.deepcopy(original);e['targets']=raw(list(e['targets'][0]))
   with self.subTest(targets=e['targets']),self.assertRaises(ValueError):a.require_skyscraper_suitable(e)
 def test_prior_eliminations_are_not_reintroduced_after_a_fill(self):
  # Synthetic transition state, not a captured Root or an unproved lesson setup.
  grid=[0]*81;cs={i:set(range(1,10))for i in range(81)};cs[0].remove(9);cs[1]={1}
  w=next(w for w in a.deductions(grid,cs,7)if w.get('placement')==[1,1])
  a.apply_deduction(grid,cs,w);self.assertNotIn(9,cs[0]);self.assertIn(9,a._candidates(grid)[0]);self.assertEqual(grid[1],1)

if __name__=='__main__':unittest.main()
