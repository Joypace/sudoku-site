"""Global BUG parity and real forced crowded traces are separate obligations."""
from pathlib import Path
import copy,importlib.util,unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('bug_lesson',ROOT/'tools/validate_lessons.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
FIXTURE={'slug': 'bug-plus-one', 'grid': '502408000603507000748103590156374829389215060427986153861732945974651000235849671', 'solutionCount': 1, 'initialStatus': 'dilemma', 'initialSingles': 0, 'pattern': {'cell': 17, 'digit': 2, 'pair': [4, 8], 'cells': [1, 4, 6, 7, 8, 10, 13, 15, 16, 17, 22, 26, 42, 44, 69, 70, 71], 'eliminations': [[17, 4], [17, 8]]}, 'targets': [[17, 4], [17, 8]], 'branches': [[[17, 4], [16, 8], [7, 1], [6, 3]], [[17, 2]], [[17, 8], [16, 1], [7, 3], [6, 7]]], 'branchOutcomes': [{'kind': 'uniqueness-contradiction', 'witness': {'kind': 'bug-complement', 'cell': 17, 'digit': 2}}, {'kind': 'valid'}, {'kind': 'uniqueness-contradiction', 'witness': {'kind': 'bug-complement', 'cell': 17, 'digit': 2}}], 'frames': [[0, 0, 9, 9]], 'labels': [[0, 1, 1], [0, 1, 9], [0, 4, 6], [0, 4, 9], [0, 6, 3], [0, 6, 7], [0, 7, 1], [0, 7, 3], [0, 8, 6], [0, 8, 7], [1, 1, 1], [1, 1, 9], [1, 4, 2], [1, 4, 9], [1, 6, 4], [1, 6, 2], [1, 7, 1], [1, 7, 8], [1, 8, 4], [1, 8, 2], [1, 8, 8], [2, 4, 2], [2, 4, 6], [2, 8, 2], [2, 8, 6], [4, 6, 4], [4, 6, 7], [4, 8, 4], [4, 8, 7], [7, 6, 3], [7, 6, 2], [7, 7, 3], [7, 7, 8], [7, 8, 2], [7, 8, 8]], 'uniquenessPremise': {'kind': 'unique-root', 'solutionCount': 1}, 'sourceFamily': 'fc3f519aed79e01a', 'origin': 'original Sudoku Let’s Try practice puzzle; digit-relabelled original family', 'originalGrid': '502000000000007000008103000006000809000205000000080053060700040970600000000840601', 'completedForcedMoves': 40, 'digitRelabeling': {'permutation': [1, 5, 3, 4, 2, 6, 7, 8, 9], 'sourceGridSHA256': '6f26bd41be580e0b405665ce26dbd26ae05c01b8bc98615130a8319b59e25096', 'sourceGrid': '205408000603207000748103290126374859389512060457986123861735942974621000532849671', 'sourceOriginalGrid': '205000000000007000008103000006000809000502000000080023060700040970600000000840601', 'sourceCompletedForcedMoves': 40, 'sourceOriginalGridSHA256': '0237afe93aedd09fd820650cdcc486e598cc552499da23bd17ddb0677dd7c2f0'}, 'nativeWarnings': [{'kind': 'crowded', 'constraints': [[0, 4, 6], [1, 4, 6], [2, 6, 1], [2, 8, 6], [3, 5, 6]]}, {'kind': 'valid'}, {'kind': 'crowded', 'constraints': [[0, 4, 8], [1, 4, 3], [2, 6, 3], [3, 5, 3]]}]}
class BugProof(unittest.TestCase):
 def test_global_two_home_condition_and_visible_forced_traces(self):
  (lambda x:p._bug.validate_pattern(x,p.unique_solution))(copy.deepcopy(FIXTURE))
 def test_root_unique_is_checked_once_not_bad_trial_completions(self):
  with patch.object(p,'unique_solution',wraps=p.unique_solution) as count:(lambda x:p._bug.validate_pattern(x,p.unique_solution))(copy.deepcopy(FIXTURE))
  count.assert_called_once_with(FIXTURE['grid'])
  with patch.object(p,'unique_solution',side_effect=ValueError('not unique')):
   with self.assertRaisesRegex(ValueError,'not unique'):(lambda x:p._bug.validate_pattern(x,p.unique_solution))(copy.deepcopy(FIXTURE))
 def test_two_notes_per_cell_alone_does_not_prove_bug(self):
  g=list(map(int,FIXTURE['grid']));cs=p._bug._b._candidates(g);cs[13]=frozenset({4,9})
  with self.assertRaisesRegex(ValueError,'exactly two homes'):p._bug._bug(FIXTURE['pattern'],g,cs)
 def test_native_warning_cannot_be_generic_uniqueness_incomplete_or_retyped(self):
  for mode in ['generic','uniqueness','missing-set','float-id','wrong-global-witness']:
   e=copy.deepcopy(FIXTURE)
   if mode=='generic':e['nativeWarnings'][0]={'kind':'invalid'}
   if mode=='uniqueness':e['nativeWarnings'][0]['kind']='uniqueness'
   if mode=='missing-set':e['nativeWarnings'][0]['constraints']=e['nativeWarnings'][0]['constraints'][:-1]
   if mode=='float-id':e['nativeWarnings'][0]['constraints'][0][0]=0.0
   if mode=='wrong-global-witness':e['branchOutcomes'][0]['witness']={'kind':'two-solutions','count':2}
   with self.subTest(mode=mode),self.assertRaises(ValueError):(lambda x:p._bug.validate_pattern(x,p.unique_solution))(e)
 def test_second_guesses_and_continuing_past_first_warning_are_rejected(self):
  e=copy.deepcopy(FIXTURE);e['branches'][0][1]=[69,2]
  with self.assertRaisesRegex(ValueError,'Only the founding move'):(lambda x:p._bug.validate_pattern(x,p.unique_solution))(e)
  e=copy.deepcopy(FIXTURE);e['branches'][0].append([0,1])
  with self.assertRaisesRegex(ValueError,'Stop at the first crowded warning'):(lambda x:p._bug.validate_pattern(x,p.unique_solution))(e)
 def test_full_roof_candidates_targets_and_starting_notes_are_required(self):
  for mode in ['missing-case','missing-target','missing-label','wrong-count']:
   e=copy.deepcopy(FIXTURE)
   if mode=='missing-case':e['branches']=e['branches'][:-1];e['branchOutcomes']=e['branchOutcomes'][:-1];e['nativeWarnings']=e['nativeWarnings'][:-1]
   if mode=='missing-target':e['targets']=e['targets'][:-1]
   if mode=='missing-label':e['labels']=e['labels'][:-1]
   if mode=='wrong-count':e['uniquenessPremise']['solutionCount']=True
   with self.subTest(mode=mode),self.assertRaises(ValueError):(lambda x:p._bug.validate_pattern(x,p.unique_solution))(e)
if __name__=='__main__':unittest.main()
