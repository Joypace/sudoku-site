"""A group is an OR of two live positions, not a made-up strong pair."""
from pathlib import Path
from itertools import product
import copy,json,sys,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as owner
b=owner._intermediate;x=owner._grouped
class GroupedAIC(unittest.TestCase):
 def cases(self):return json.loads((ROOT/'test/fixtures/grouped_aic.json').read_bytes())['cases']
 def test_actual_core_examples_and_stories_preserve_inputs(self):
  for c in self.cases():
   before=copy.deepcopy(c);x.validate(c['example'],base=b);x.validate_story(c['scenario'],c['example'],common=owner._stories,base=b,valid_copy=owner._sue);self.assertEqual(c,before)
 def test_three_copies_exhaust_exactly_one_actual_unit(self):
  for c in self.cases():
   e=c['example'];p=e['pattern'];choices=p['rootConstraint']['choices'];self.assertEqual([a[0]for a in e['branches']],choices);self.assertEqual(len(choices),3);self.assertEqual(len({d for i,d in choices}),1)
 def test_group_or_tail_endpoint_covers_all_boolean_assignments(self):
  for c in self.cases():
   n=len(c['example']['pattern']['path']);allowed=0
   for a in product([False,True],repeat=n+2):
    tail=a[:n];g=a[n:]
    if sum([tail[0],*g])!=1:continue
    if any(tail[k]and tail[k+1]for k in range(0,n-1,2)):continue
    if any(not(tail[k]or tail[k+1])for k in range(1,n-1,2)):continue
    allowed+=1;self.assertTrue(any(g)or tail[-1])
   self.assertGreater(allowed,0)
 def test_incomplete_groups_invented_links_and_extra_guesses_rejected(self):
  mutations=[lambda e:e['pattern']['groupCells'].pop(),lambda e:e['pattern']['rootConstraint']['choices'].pop(),lambda e:e['pattern']['strongConstraints'].pop(),lambda e:e['pattern']['weakConstraints'][0].__setitem__('kind','invented'),lambda e:e['targets'].pop(),lambda e:e['branches'][0].append(e['branches'][0][0]),lambda e:e['pattern']['rootConstraint'].__setitem__('digit',True),lambda e:e['pattern'].__setitem__('kind','fish')]
  for mutate in mutations:
   e=copy.deepcopy(self.cases()[0]['example']);mutate(e)
   with self.assertRaises(ValueError):x.validate(e,base=b)
 def test_strict_json_choice_contract_not_weakened_by_discovery_adapter(self):
  e=self.cases()[0]['example'];p=e['pattern'];r=p['rootConstraint'];n={'row':0,'column':9,'box':18}[r['unit']]+r['unitIndex']
  with self.assertRaises(ValueError):x.prepare(e['grid'],n,r['digit'],p['groupCells'],[tuple(q)for q in p['path']],base=b)
  self.assertEqual(x.prepare(e['grid'],n,r['digit'],p['groupCells'],p['path'],base=b)['targets'],e['targets'])
 def test_lost_original_notes_copy_fills_or_result_visibility_rejected(self):
  c=self.cases()[0]
  for mutate in [lambda s:s['expected']['notes'].pop(),lambda s:s['expected']['slotFills'].pop(),lambda s:s['presentation'].__setitem__('trialFrames',[])]:
   s=copy.deepcopy(c['scenario']);mutate(s)
   with self.assertRaises(ValueError):x.validate_story(s,c['example'],common=owner._stories,base=b,valid_copy=owner._sue)
 def test_own_rule_is_not_used_against_its_examples(self):
  catalogue=json.loads((ROOT/'learn/curriculum.json').read_bytes())
  for c in self.cases():self.assertEqual(owner._expert_prior.audit(c['example'],catalogue=catalogue,unique_root=owner.unique_solution,technique='grouped-aic')['state'],'PASS')
 def test_actual_native_export_cannot_skip_the_earlier_technique_guard(self):
  from unittest.mock import patch
  e=json.loads((ROOT/'learn/grouped-aic/examples.json').read_bytes())[0]
  with patch.object(owner._expert_prior,'require_suitable',side_effect=ValueError('GROUPED-EARLIER-GUARD'))as guard:
   with self.assertRaisesRegex(ValueError,'GROUPED-EARLIER-GUARD'):owner.check_svg(ROOT/'learn/grouped-aic/example-1.svg',ROOT/'learn/grouped-aic/example-1.json',e)
   guard.assert_called_once()
if __name__=='__main__':unittest.main()
