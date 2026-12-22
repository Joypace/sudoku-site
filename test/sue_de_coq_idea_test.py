"""The copies expose why the shared cells must use one digit of each pair."""
from pathlib import Path
from itertools import product,combinations
import unittest,copy,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as v,sue_de_coq_idea as x
b=v._intermediate;sue=v._sue
class SueIdea(unittest.TestCase):
 def cases(self):return json.loads((ROOT/'test/fixtures/sue_de_coq_idea.json').read_bytes())['cases']
 def check(self,e):x.validate(e,base=b,sue=sue)
 def story(self,s,e):x.validate_story(s,e,base=b,sue=sue)
 def test_actual_core_pair_refutations_and_scenes_are_exact_and_immutable(self):
  for c in self.cases():
   before=copy.deepcopy(c);self.check(c['example']);self.story(c['scenario'],c['example']);self.assertEqual(c,before);self.assertEqual(c['scenario']['expected']['validSlots'],[0]);self.assertEqual(c['scenario']['expected']['overlays'],[])
 def test_every_valid_local_assignment_uses_one_number_from_each_pair(self):
  for c in self.cases():
   e=c['example'];p=e['pattern'];cs=b._candidates(list(map(int,e['grid'])));named=p['intersection']+[p['lineCell'],p['boxCell']];count=0
   for values in product(*(cs[i]for i in named)):
    a=dict(zip(named,values))
    if any(a[i]==a[j]and j in b.PEERS[i]for i,j in combinations(named,2)):continue
    count+=1
    for key in ['lineDigits','boxDigits']:self.assertEqual(sum(a[i]in p[key]for i in p['intersection']),1)
    for i,d in e['targets']:self.assertTrue(any(a[j]==d and j in b.PEERS[i]for j in named))
   self.assertGreater(count,0)
 def test_only_the_named_second_shared_fill_may_be_free(self):
  for change in [lambda e:e['branches'][0].append(e['branches'][0][0]),lambda e:e['branches'][0][1].__setitem__(0,e['pattern']['lineCell']),lambda e:e['branches'][0][1].__setitem__(1,e['pattern']['boxDigits'][0]),lambda e:e.__setitem__('branchCoverage',{'kind':'constraint-choice-set'})]:
   e=copy.deepcopy(self.cases()[0]['example']);change(e)
   with self.assertRaises(ValueError):self.check(e)
 def test_four_cells_disjoint_pairs_all_targets_and_all_warning_fields_are_required(self):
  changes=[lambda e:e['pattern'].__setitem__('intersection',e['pattern']['intersection'][:1]),lambda e:e['pattern'].__setitem__('lineDigits',e['pattern']['boxDigits']),lambda e:e['targets'].pop(),lambda e:e['targets'].reverse(),lambda e:e['branchOutcomes'][0]['warnings'].__setitem__('crowded',1),lambda e:e['branchOutcomes'][0].__setitem__('cell',80),lambda e:e['pattern'].__setitem__('box',True)]
  for change in changes:
   e=copy.deepcopy(self.cases()[0]['example']);change(e)
   with self.assertRaises(ValueError):self.check(e)
 def test_no_hidden_input_valid_board_claim_overlay_or_lost_root_note(self):
  c=self.cases()[0]
  for change in [lambda s:s['expected']['slotFills'].pop(),lambda s:s['expected']['notes'].pop(),lambda s:s['expected']['fills'].pop(),lambda s:s['expected'].__setitem__('validSlots',[0,1,2]),lambda s:s['expected'].__setitem__('overlays',[[1,0]]),lambda s:s['expected']['emptyCellWarnings'].pop(),lambda s:s['presentation']['trialFrames'].__setitem__(0,0),lambda s:s['frames'].insert(0,{'do':'tap','at':{'part':'status'},'time':0})]:
   s=copy.deepcopy(c['scenario']);change(s)
   with self.assertRaises(ValueError):self.story(s,c['example'])
 def test_no_second_technique_or_unrelated_cell_trial_can_be_relabelled(self):
  old=json.loads((ROOT/'test/fixtures/sue_de_coq.json').read_bytes())['cases'][1]['example']
  with self.assertRaises(ValueError):self.check(old)
 def test_one_sided_and_three_shared_cell_examples_do_not_meet_this_demonstration(self):
  old=json.loads((ROOT/'test/fixtures/sue_de_coq.json').read_bytes())['cases']
  with self.assertRaisesRegex(ValueError,'BOTH'):x.derive(old[0]['example'],base=b,sue=sue)
  with self.assertRaisesRegex(ValueError,'exactly two shared'):x.derive(old[2]['example'],base=b,sue=sue)
 def test_initial_singles_and_guessing_five_are_not_admitted(self):
  e=copy.deepcopy(self.cases()[0]['example']);i,d=e['branches'][0][0];g=list(e['grid']);g[i]=str(d);e['grid']=''.join(g)
  with self.assertRaises(ValueError):self.check(e)
  e=copy.deepcopy(self.cases()[0]['example']);e['branches'][0][0][1]=5
  with self.assertRaises(ValueError):self.check(e)
 def test_the_actual_svg_owner_always_checks_simpler_techniques(self):
  from unittest.mock import patch
  e=json.loads((ROOT/'learn/sue-de-coq/examples.json').read_bytes())[0]
  with patch.object(v._expert_prior,'require_suitable',side_effect=ValueError('OWNING-SIMPLER-GUARD'))as guard:
   with self.assertRaisesRegex(ValueError,'OWNING-SIMPLER-GUARD'):v.check_svg(ROOT/'learn/sue-de-coq/example-1.svg',ROOT/'learn/sue-de-coq/example-1.json',e)
   guard.assert_called_once()
 def test_additional_clash_is_exactly_declared_not_silently_ignored(self):
  c=self.cases()[2];w=c['example']['branchOutcomes'][1]['warnings'];self.assertEqual(w['crowdedConstraints'],[[0,1,0]]);self.assertEqual(w['emptyCells'],[14]);e=copy.deepcopy(c['example']);e['branchOutcomes'][1]['warnings']['crowded']=0;e['branchOutcomes'][1]['warnings']['crowdedConstraints']=[]
  with self.assertRaises(ValueError):self.check(e)
if __name__=='__main__':unittest.main()
