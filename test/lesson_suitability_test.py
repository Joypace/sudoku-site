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


class KiteSuitabilityTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.data=json.loads((HERE/'fixtures/kite_suitability.json').read_bytes())
 def test_old_kites_have_same_target_shortcuts(self):
  for e in self.data['oldExamples']:
   with self.subTest(example=e['id']),self.assertRaises(a.SimplerTechniqueFound):a.require_kite_suitable(e)
  e=self.data['oldExamples'][1];grid=list(map(int,e['grid']))
  matches=[w for w in a.skyscraper_deductions(grid,a._candidates(grid))if a.targets_for(e)&set(map(tuple,w['eliminations']))]
  self.assertTrue(matches)
  for w in matches:
   targets,_,_=a._basis._two_links('skyscraper',w['pattern'],a._candidates(grid))
   self.assertEqual(targets,set(map(tuple,w['eliminations'])))
 def test_every_candidate_retains_full_kite_targets_after_simpler_closure(self):
  for e in self.data['candidateExamples']:
   with self.subTest(pattern=e['pattern']):
    before=copy.deepcopy(e);owner.PROOFS['two-string-kite'](e)
    result=a.require_kite_suitable(e)
    self.assertEqual(e,before);self.assertTrue(result['fixedPoint']);self.assertEqual(len(result['checkedRules']),13)
    self.assertTrue(all(not(a.targets_for(e)&set(map(tuple,w['eliminations'])))for w in result['steps']))
 def test_skyscraper_enumerates_both_orientations_without_first_match_filter(self):
  # Transposition is an independent Sudoku symmetry: every row proof must
  # remain a column proof with its full transformed target set.
  e=self.data['oldExamples'][1];g=list(map(int,e['grid']));trans=lambda i:i%9*9+i//9
  original=list(a.skyscraper_deductions(g,a._candidates(g)));self.assertTrue(original)
  gt=[g[trans(i)]for i in range(81)];turned=list(a.skyscraper_deductions(gt,a._candidates(gt)))
  expected={(w['digits'][0],tuple(sorted((trans(i),d)for i,d in w['eliminations'])))for w in original}
  actual={(w['digits'][0],tuple(sorted(map(tuple,w['eliminations']))))for w in turned}
  self.assertEqual(expected,actual)

class XYWingSuitabilityTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=json.loads((HERE/'fixtures/xy_wing_suitability.json').read_bytes())
 def test_all_old_xy_examples_have_same_target_shortcuts(self):
  for e in self.data['oldExamples']:
   with self.subTest(example=e['id']),self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_xy_wing_suitable(e)
   self.assertTrue(a.targets_for(e)&set(map(tuple,caught.exception.witness['matchingTargets'])))
  e=self.data['oldExamples'][1]
  with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_xy_wing_suitable(e)
  w=caught.exception.witness;self.assertEqual(w['phase'],'simpler-only-closure');self.assertEqual(w['technique'],'naked-single')
  grid=list(map(int,e['grid']));cs={i:set(v)for i,v in a._candidates(grid).items()}
  self.assertIn(3,cs[14])
  for step in [*w['precedingSteps'],w]:
   if 'placement'in step:self.assertIn(tuple(step['placement']),a._basis._forced(grid,cs))
   a.apply_deduction(grid,cs,step)
  self.assertNotIn(3,cs.get(14,set()))
 def test_candidate_full_targets_survive_all_fourteen_prerequisites(self):
  for e in self.data['candidateExamples']:
   with self.subTest(pattern=e['pattern']):
    before=copy.deepcopy(e);owner.PROOFS['xy-wing'](e);r=a.require_xy_wing_suitable(e)
    self.assertEqual(e,before);self.assertEqual(len(r['checkedRules']),14);self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming'])
 def test_kite_lower_rule_is_exhaustive_under_transposition(self):
  e=json.loads((ROOT/'learn/two-string-kite/examples.json').read_bytes())[0];g=list(map(int,e['grid']));cs=a._candidates(g)
  original=list(a.kite_deductions(g,cs));wanted=a.targets_for(e)
  self.assertTrue(any(wanted==set(map(tuple,w['eliminations']))and w['digits']==[e['pattern']['digit']]for w in original))
  trans=lambda i:i%9*9+i//9;gt=[g[trans(i)]for i in range(81)]
  turned=list(a.kite_deductions(gt,a._candidates(gt)))
  expected={(w['digits'][0],tuple(sorted((trans(i),d)for i,d in w['eliminations'])))for w in original}
  actual={(w['digits'][0],tuple(sorted(map(tuple,w['eliminations']))))for w in turned};self.assertEqual(expected,actual)

class SwordfishSuitabilityTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=json.loads((HERE/'fixtures/swordfish_unit_examples.json').read_bytes())
 def test_old_advertised_targets_have_simpler_shortcuts(self):
  for e in self.data['legacyExamples']:
   with self.subTest(example=e['id']),self.assertRaises(a.SimplerTechniqueFound):a.require_swordfish_suitable(e)
 def test_replacements_keep_all_targets_and_resist_seventeen_methods(self):
  for e in self.data['unitExamples']:
   before=copy.deepcopy(e);owner.PROOFS['swordfish'](e);r=a.require_swordfish_suitable(e)
   self.assertEqual(e,before);self.assertEqual(len(r['checkedRules']),17);self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming'])
 def test_lower_xy_enumerator_preserves_full_targets_under_transposition(self):
  e=json.loads((ROOT/'learn/xy-wing/examples.json').read_bytes())[0];g=list(map(int,e['grid']));original=list(a.xy_wing_deductions(g,a._candidates(g)));self.assertTrue(any(a.targets_for(e)==set(map(tuple,w['eliminations']))for w in original))
  trans=lambda i:i%9*9+i//9;gt=[g[trans(i)]for i in range(81)];turned=list(a.xy_wing_deductions(gt,a._candidates(gt)))
  expected={(tuple(w['digits']),tuple(sorted((trans(i),d)for i,d in w['eliminations'])))for w in original};actual={(tuple(w['digits']),tuple(sorted(map(tuple,w['eliminations']))))for w in turned};self.assertEqual(expected,actual)

class XWingSuitabilityTests(unittest.TestCase):
 def test_original_three_puzzles_keep_complete_targets_after_basic_closure(self):
  for e in json.loads((ROOT/'learn/x-wing/examples.json').read_bytes()):
   before=copy.deepcopy(e);owner.PROOFS['x-wing'](e);r=a.require_x_wing_suitable(e)
   self.assertEqual(e,before);self.assertEqual(len(r['checkedRules']),11);self.assertNotIn('x-wing',r['checkedRules']);self.assertEqual(r['targetCount'],len(e['targets']));self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming'])
 def test_genuine_xwing_with_same_pointing_targets_is_not_suitable(self):
  f=json.loads((HERE/'fixtures/x_wing_suitability.json').read_bytes());e=f['example'];owner.PROOFS['x-wing'](e);w=f['pointingWitness'];line=w['otherUnit']
  owner.pointing({'grid':e['grid'],'boxIndex':w['unit']-18,'line':'row'if line<9 else'column','lineIndex':line%9,'digit':w['digits'][0],'positions':w['cells'],'targets':[i for i,d in w['eliminations']]})
  with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_x_wing_suitable(e)
  self.assertEqual(caught.exception.witness['technique'],'pointing');self.assertEqual(set(map(tuple,caught.exception.witness['matchingTargets'])),a.targets_for(e))
 def test_flat_target_normalization_does_not_admit_numeric_aliases_or_duplicates(self):
  e=json.loads((ROOT/'learn/x-wing/examples.json').read_bytes())[0]
  for mutate in [lambda x:x.__setitem__('digit',True),lambda x:x.__setitem__('digit',float(x['digit'])),lambda x:x['targets'].__setitem__(0,float(x['targets'][0])),lambda x:x['targets'].__setitem__(0,True),lambda x:x['targets'].append(x['targets'][0])]:
   bad=copy.deepcopy(e);mutate(bad)
   with self.assertRaises(ValueError):a.require_x_wing_suitable(bad)


class NakedPairSuitabilityTests(unittest.TestCase):
 def test_three_original_pairs_keep_full_targets_after_simpler_closure(self):
  for e in json.loads((ROOT/'learn/naked-pair/examples.json').read_bytes()):
   before=copy.deepcopy(e);owner.PROOFS['naked-pair'](e);r=a.require_naked_pair_suitable(e)
   self.assertEqual(e,before);self.assertEqual(len(r['checkedRules']),5);self.assertEqual(r['targetCount'],len(e['targets']));self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming'])
 def test_genuine_pair_with_same_pointing_elimination_is_not_teaching_example(self):
  f=json.loads((HERE/'fixtures/naked_pair_suitability.json').read_bytes());e=f['example'];owner.PROOFS['naked-pair'](e);w=f['pointingWitness'];line=w['otherUnit']
  owner.pointing({'grid':e['grid'],'boxIndex':w['unit']-18,'line':'row'if line<9 else'column','lineIndex':line%9,'digit':w['digits'][0],'positions':w['cells'],'targets':[i for i,d in w['eliminations']]})
  with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_naked_pair_suitable(e)
  self.assertEqual(caught.exception.witness['technique'],'pointing');self.assertEqual(set(map(tuple,caught.exception.witness['matchingTargets'])),a.targets_for(e))


class HiddenPairSuitabilityTests(unittest.TestCase):
 def test_original_hidden_pairs_have_simpler_same_target_exclusions(self):
  f=json.loads((HERE/'fixtures/hidden_pair_suitability.json').read_bytes())
  for e in f['legacyExamples']:
   owner.PROOFS['hidden-pair'](e)
   with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_hidden_pair_suitable(e)
   w=caught.exception.witness;self.assertTrue(set(map(tuple,w['matchingTargets']))&a.targets_for(e));self.assertIn(w['technique'],a.HIDDEN_PAIR_SIMPLER_RULES)
 def test_replacements_keep_full_hidden_pair_targets_after_simpler_closure(self):
  f=json.loads((HERE/'fixtures/hidden_pair_suitability.json').read_bytes())
  for e in f['replacementExamples']:
   before=copy.deepcopy(e);owner.PROOFS['hidden-pair'](e);r=a.require_hidden_pair_suitable(e)
   self.assertEqual(e,before);self.assertEqual(len(r['checkedRules']),7);self.assertEqual(r['targetCount'],len(e['targets']));self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming'])


 def test_hidden_pair_examples_cannot_be_shortcuts_for_an_earlier_naked_pair(self):
  f=json.loads((HERE/'fixtures/hidden_pair_suitability.json').read_bytes())
  for e in f['pairShortcutExamples']:
   owner.PROOFS['hidden-pair'](e)
   a._require_suitable(e,a.NAKED_PAIR_SIMPLER_RULES,'Earlier insufficient five-method check',lambda g,c:a.deductions(g,c,4))
   with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_hidden_pair_suitable(e)
   self.assertEqual(caught.exception.witness['technique'],'naked-pair');self.assertTrue(caught.exception.witness['matchingTargets'])

class PointingSuitabilityTests(unittest.TestCase):
 def test_all_original_targets_survive_repeated_simpler_single_deductions(self):
  for e in json.loads((ROOT/'learn/pointing/examples.json').read_bytes()):
   before=copy.deepcopy(e);owner.PROOFS['pointing'](e);r=a.require_pointing_suitable(e)
   self.assertEqual(e,before);self.assertEqual(r['targetCount'],len(e['targets']));self.assertEqual(len(r['checkedRules']),3);self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming'])
 def test_pointing_flat_targets_reject_aliases_and_duplicates(self):
  e=json.loads((ROOT/'learn/pointing/examples.json').read_bytes())[0]
  for mutate in [lambda x:x.__setitem__('digit',True),lambda x:x.__setitem__('digit',float(x['digit'])),lambda x:x['targets'].__setitem__(0,True),lambda x:x['targets'].append(x['targets'][0])]:
   bad=copy.deepcopy(e);mutate(bad)
   with self.assertRaises(ValueError):a.require_pointing_suitable(bad)

class ClaimingSuitabilityTests(unittest.TestCase):
 def test_all_original_targets_survive_repeated_simpler_single_deductions(self):
  for e in json.loads((ROOT/'learn/claiming/examples.json').read_bytes()):
   before=copy.deepcopy(e);owner.PROOFS['claiming'](e);r=a.require_claiming_suitable(e)
   self.assertEqual(e,before);self.assertEqual(r['targetCount'],len(e['targets']));self.assertEqual(r['checkedRules'],['full-house','naked-single','hidden-single']);self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming'])
 def test_claiming_flat_targets_reject_aliases_and_duplicates(self):
  e=json.loads((ROOT/'learn/claiming/examples.json').read_bytes())[0]
  for mutate in [lambda x:x.__setitem__('digit',True),lambda x:x.__setitem__('digit',float(x['digit'])),lambda x:x['targets'].__setitem__(0,True),lambda x:x['targets'].append(x['targets'][0])]:
   bad=copy.deepcopy(e);mutate(bad)
   with self.assertRaises(ValueError):a.require_claiming_suitable(bad)

class LockedPairSuitabilityTests(unittest.TestCase):
 def test_all_original_targets_in_both_houses_survive_simpler_closure(self):
  for e in json.loads((ROOT/'learn/locked-pair/examples.json').read_bytes()):
   before=copy.deepcopy(e);owner.PROOFS['locked-pair'](e);r=a.require_locked_pair_suitable(e)
   self.assertEqual(e,before);self.assertEqual(r['targetCount'],len(e['targets']));self.assertEqual(r['checkedRules'],list(a.NAKED_PAIR_SIMPLER_RULES));self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming'])

class NakedTripleSuitabilityTests(unittest.TestCase):
 def test_replacements_keep_every_target_through_all_eight_simpler_methods(self):
  for e in json.loads((HERE/'fixtures/naked_triple_suitability.json').read_bytes())['qualifiedExamples']:
   before=copy.deepcopy(e);owner.PROOFS['naked-triple'](e);r=a.require_naked_triple_suitable(e)
   self.assertEqual(e,before);self.assertEqual(r['targetCount'],len(e['targets']));self.assertEqual(r['checkedRules'],list(a.NAKED_TRIPLE_SIMPLER_RULES));self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming'])
 def test_original_triples_with_even_one_pointing_shortcut_are_rejected(self):
  for row in json.loads((HERE/'fixtures/naked_triple_suitability.json').read_bytes())['originalShortcutExamples']:
   e=row['example'];w=row['pointingWitness'];owner.PROOFS['naked-triple'](e);line=w['otherUnit']
   owner.pointing({'grid':e['grid'],'boxIndex':w['unit']-18,'line':'row'if line<9 else'column','lineIndex':line%9,'digit':w['digits'][0],'positions':w['cells'],'targets':[i for i,d in w['eliminations']]})
   before=copy.deepcopy(e)
   with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_naked_triple_suitable(e)
   self.assertEqual(e,before);self.assertEqual(caught.exception.witness['technique'],'pointing');self.assertTrue(set(map(tuple,caught.exception.witness['matchingTargets']))&set(map(tuple,e['targets'])))

class LockedTripleSuitabilityTests(unittest.TestCase):
 def test_complete_old_examples_reject_even_one_simpler_same_target(self):
  f=json.loads((HERE/'fixtures/locked_triple_suitability.json').read_bytes())
  for e,method in zip(f['legacyExamples'],f['expectedShortcutMethods']):
   before=copy.deepcopy(e);owner.PROOFS['locked-triple'](e)
   with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_locked_triple_suitable(e)
   self.assertEqual(e,before);self.assertEqual(caught.exception.witness['technique'],method);self.assertTrue(set(map(tuple,caught.exception.witness['matchingTargets']))&a.targets_for(e))

 def test_replacements_preserve_all_dual_house_targets_through_simpler_closure(self):
  for e in json.loads((HERE/'fixtures/locked_triple_suitability.json').read_bytes())['qualifiedExamples']:
   before=copy.deepcopy(e);owner.PROOFS['locked-triple'](e);r=a.require_locked_triple_suitable(e)
   self.assertEqual(e,before);self.assertEqual(r['targetCount'],len(e['targets']));self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming']);self.assertEqual(r['checkedRules'],list(a.NAKED_TRIPLE_SIMPLER_RULES))

class HiddenTripleSuitabilityTests(unittest.TestCase):
 def test_old_examples_with_simpler_target_exclusions_are_rejected(self):
  f=json.loads((HERE/'fixtures/hidden_triple_suitability.json').read_bytes())
  for e,method in zip(f['legacyExamples'],f['expectedShortcutMethods']):
   owner.PROOFS['hidden-triple'](e);before=copy.deepcopy(e)
   with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_hidden_triple_suitable(e)
   self.assertEqual(e,before);self.assertEqual(caught.exception.witness['technique'],method);self.assertTrue(set(map(tuple,caught.exception.witness['matchingTargets']))&a.targets_for(e))
 def test_all_new_hidden_targets_survive_eight_method_closure(self):
  for e in json.loads((HERE/'fixtures/hidden_triple_suitability.json').read_bytes())['qualifiedExamples']:
   before=copy.deepcopy(e);owner.PROOFS['hidden-triple'](e);r=a.require_hidden_triple_suitable(e)
   self.assertEqual(e,before);self.assertEqual(r['targetCount'],len(e['targets']));self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming'])

class XYZWingSuitabilityTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=json.loads((HERE/'fixtures/xyz_wing_suitability.json').read_bytes())
 def test_legacy_single_and_pair_shortcuts_reject_whole_examples(self):
  for e,method in zip(self.data['legacyExamples'][:2],['naked-single','naked-pair']):
   before=copy.deepcopy(e)
   with self.subTest(example=e['id']),self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_xyz_wing_suitable(e)
   self.assertEqual(caught.exception.witness['technique'],method);self.assertEqual(e,before)
   self.assertTrue(a.targets_for(e)&set(map(tuple,caught.exception.witness['matchingTargets'])))
 def test_swordfish_is_checked_beyond_the_previous_prerequisite_scope(self):
  e=self.data['earlierSwordfish'];owner.PROOFS['swordfish'](e)
  self.assertTrue(a.require_swordfish_suitable(e)['fixedPoint'])
  with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_xyz_wing_suitable(e)
  self.assertEqual(caught.exception.witness['technique'],'swordfish')
 def test_complete_xyz_targets_survive_eighteen_method_closure(self):
  for e in self.data['qualifiedExamples']:
   with self.subTest(example=e['id']):
    before=copy.deepcopy(e);owner.PROOFS['xyz-wing'](e);r=a.require_xyz_wing_suitable(e)
    self.assertEqual(len(r['checkedRules']),18);self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming']);self.assertEqual(r['targetCount'],len(e['targets']));self.assertEqual(e,before)

class WWingSuitabilityTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=json.loads((HERE/'fixtures/w_wing_suitability.json').read_bytes())
 def test_two_unsuitable_legacy_examples_are_rejected_without_target_trimming(self):
  for e,method in zip(self.data['legacyExamples'][1:],['full-house','claiming']):
   before=copy.deepcopy(e)
   with self.subTest(example=e['id']),self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_w_wing_suitable(e)
   self.assertEqual(e,before);self.assertEqual(caught.exception.witness['technique'],method);self.assertTrue(a.targets_for(e)&set(map(tuple,caught.exception.witness['matchingTargets'])))
 def test_xyz_wing_is_an_additional_same_target_guard(self):
  e=self.data['earlierXYZ'];owner.PROOFS['xyz-wing'](e);self.assertTrue(a.require_xyz_wing_suitable(e)['fixedPoint'])
  with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_w_wing_suitable(e)
  self.assertEqual(caught.exception.witness['technique'],'xyz-wing');self.assertTrue(a.targets_for(e)&set(map(tuple,caught.exception.witness['matchingTargets'])))
 def test_xyz_enumeration_is_complete_under_transposition(self):
  e=self.data['earlierXYZ'];g=list(map(int,e['grid']));turn=lambda i:i%9*9+i//9
  raw=list(a.xyz_wing_deductions(g,a._candidates(g)));self.assertTrue(raw)
  gt=[g[turn(i)]for i in range(81)];actual=list(a.xyz_wing_deductions(gt,a._candidates(gt)))
  key=lambda w:(w['pattern']['digit'],w['pattern']['pivot'],tuple(w['pattern']['wings']),tuple(sorted(map(tuple,w['eliminations']))))
  expected={(w['pattern']['digit'],turn(w['pattern']['pivot']),tuple(sorted(turn(i)for i in w['pattern']['wings'])),tuple(sorted((turn(i),d)for i,d in w['eliminations'])))for w in raw}
  self.assertEqual(expected,{key(w)for w in actual})
 def test_complete_w_targets_survive_nineteen_method_closure(self):
  self.assertEqual(len(self.data['qualifiedExamples']),3)
  for e in self.data['qualifiedExamples']:
   with self.subTest(example=e['id']):
    before=copy.deepcopy(e);owner.PROOFS['w-wing'](e);r=a.require_w_wing_suitable(e);self.assertEqual(e,before);self.assertEqual(len(r['checkedRules']),19);self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming']);self.assertEqual(r['targetCount'],len(e['targets']))

class EmptyRectangleSuitabilityTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=json.loads((HERE/'fixtures/empty_rectangle_suitability.json').read_bytes())
 def test_all_old_er_examples_have_same_target_shortcuts(self):
  for e,method in zip(self.data['legacyExamples'],['hidden-pair','two-string-kite','two-string-kite']):
   before=copy.deepcopy(e)
   with self.subTest(example=e['id']),self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_empty_rectangle_suitable(e)
   self.assertEqual(e,before);self.assertEqual(caught.exception.witness['technique'],method);self.assertTrue(a.targets_for(e)&set(map(tuple,caught.exception.witness['matchingTargets'])))
 def test_w_wing_is_an_additional_same_target_guard(self):
  e=self.data['earlierW'];owner.PROOFS['w-wing'](e);self.assertTrue(a.require_w_wing_suitable(e)['fixedPoint'])
  with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_empty_rectangle_suitable(e)
  self.assertEqual(caught.exception.witness['technique'],'w-wing')
 def test_w_enumeration_preserves_both_digit_roles_under_transposition(self):
  e=self.data['earlierW'];g=list(map(int,e['grid']));turn=lambda i:i%9*9+i//9
  raw=list(a.w_wing_deductions(g,a._candidates(g)));self.assertTrue(raw);gt=[g[turn(i)]for i in range(81)];actual=list(a.w_wing_deductions(gt,a._candidates(gt)))
  expected={(tuple(w['pattern']['digits']),tuple(sorted(turn(i)for i in w['pattern']['cells'])),tuple(sorted((turn(i),d)for i,d in w['eliminations'])))for w in raw}
  found={(tuple(w['pattern']['digits']),tuple(sorted(w['pattern']['cells'])),tuple(sorted(map(tuple,w['eliminations']))))for w in actual};self.assertEqual(expected,found)
 def test_all_complete_er_targets_survive_twenty_method_closure(self):
  self.assertEqual(len(self.data['qualifiedExamples']),3)
  for e in self.data['qualifiedExamples']:
   before=copy.deepcopy(e);owner.PROOFS['empty-rectangle'](e);r=a.require_empty_rectangle_suitable(e);self.assertEqual(e,before);self.assertEqual(len(r['checkedRules']),20);self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming']);self.assertEqual(r['targetCount'],len(e['targets']))


class TurbotSuitabilityTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=json.loads((HERE/'fixtures/turbot_suitability.json').read_bytes())
 def test_old_turbot_examples_have_simpler_same_target_deductions(self):
  for e,method in zip(self.data['legacyExamples'],['pointing','naked-single','two-string-kite']):
   before=copy.deepcopy(e)
   with self.subTest(example=e['id']),self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_turbot_suitable(e)
   self.assertEqual(e,before);self.assertEqual(caught.exception.witness['technique'],method);self.assertTrue(a.targets_for(e)&set(map(tuple,caught.exception.witness['matchingTargets'])))
 def test_empty_rectangle_is_an_additional_same_target_guard(self):
  e=self.data['earlierER'];owner.PROOFS['empty-rectangle'](e);self.assertTrue(a.require_empty_rectangle_suitable(e)['fixedPoint'])
  with self.assertRaises(a.SimplerTechniqueFound)as caught:a.require_turbot_suitable(e)
  self.assertEqual(caught.exception.witness['technique'],'empty-rectangle')
 def test_empty_rectangle_enumeration_preserves_row_column_roles_under_transposition(self):
  e=self.data['earlierER'];g=list(map(int,e['grid']));turn=lambda i:i%9*9+i//9
  raw=list(a.empty_rectangle_deductions(g,a._candidates(g)));self.assertTrue(raw);gt=[g[turn(i)]for i in range(81)];actual=list(a.empty_rectangle_deductions(gt,a._candidates(gt)))
  expected={(w['pattern']['digit'],tuple(sorted((turn(i),d)for i,d in w['eliminations'])))for w in raw};found={(w['pattern']['digit'],tuple(sorted(map(tuple,w['eliminations']))))for w in actual};self.assertEqual(expected,found)
 def test_all_complete_turbot_targets_survive_twenty_one_method_closure(self):
  self.assertEqual(len(self.data['qualifiedExamples']),3)
  for e in self.data['qualifiedExamples']:
   before=copy.deepcopy(e);owner.PROOFS['turbot-fish'](e);r=a.require_turbot_suitable(e);self.assertEqual(e,before);self.assertEqual(len(r['checkedRules']),21);self.assertTrue(r['fixedPoint']);self.assertTrue(r['noTargetTrimming']);self.assertEqual(r['targetCount'],len(e['targets']))

if __name__=='__main__':unittest.main()
