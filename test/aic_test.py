"""Mixed-literal endpoint proof, complete choices and the actual story boundary."""
from pathlib import Path
from itertools import product
from unittest.mock import patch
import sys,json,copy,time,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as owner
b=owner._intermediate;x=owner._aic;prior=owner._expert_prior
class AIC(unittest.TestCase):
 def cases(self):return json.loads((ROOT/'test/fixtures/aic.json').read_bytes())['cases']
 def test_actual_core_cases_and_recorded_stories_are_exact_and_immutable(self):
  for c in self.cases():
   e=c['example'];before=copy.deepcopy(e);x.validate(e,base=b);self.assertEqual(e,before);x.validate_story(c['scenario'],e,common=owner._stories,base=b,valid_copy=owner._sue)
 def test_endpoint_rule_for_every_assignment_allowed_by_the_link_premises(self):
  for c in self.cases():
   n=len(c['example']['pattern']['nodes']);valid=[a for a in product([False,True],repeat=n)if all(a[k]!=a[k+1]for k in range(0,n,2))and all(not(a[k]and a[k+1])for k in range(1,n-1,2))];self.assertTrue(valid);self.assertTrue(all(a[0]or a[-1]for a in valid))
 def test_invented_links_partial_choices_targets_and_free_fills_are_rejected(self):
  changes=[lambda e:e['pattern']['strongConstraints'].pop(),lambda e:e['pattern']['weakConstraints'][0].__setitem__('kind','invented'),lambda e:e['pattern'].__setitem__('nodes',e['pattern']['nodes'][:6]),lambda e:e['branchCoverage']['constraint']['choices'].pop(),lambda e:e['targets'].pop(),lambda e:e['branches'][0].append(e['branches'][0][0]),lambda e:e['pattern']['strongConstraints'][0]['choices'][0].__setitem__(1,True)]
  for change in changes:
   e=copy.deepcopy(self.cases()[0]['example']);change(e)
   with self.assertRaises(ValueError):x.validate(e,base=b)
 def test_a_pure_xy_chain_cannot_be_relabelled_aic_in_this_mixed_profile(self):
  c=json.loads((ROOT/'test/fixtures/xy_chain.json').read_bytes())['cases'][0]['example'];p=c['pattern'];nodes=[[i,v]for k,i in enumerate(p['cells'])for v in p['values'][k:k+2]];e={'slug':'aic','grid':c['grid'],'pattern':{'kind':'aic-type-1','nodes':nodes,'strongConstraints':[],'weakConstraints':[]}}
  with self.assertRaisesRegex(ValueError,'Mixed cell/unit'):x.validate(e,base=b)
 def test_story_rejects_lost_copy_fills_or_original_notes(self):
  c=self.cases()[0]
  for change in [lambda d:d['expected']['slotFills'].pop(),lambda d:d['expected']['notes'].pop()]:
   bad=copy.deepcopy(c['scenario']);change(bad)
   with self.assertRaises(ValueError):x.validate_story(bad,c['example'],common=owner._stories,base=b,valid_copy=owner._sue)
 def test_own_rule_is_ignored_but_precedes_grouped_aic(self):
  e=self.cases()[0]['example'];catalogue=json.loads((ROOT/'learn/curriculum.json').read_bytes());self.assertEqual(prior.audit(e,catalogue=catalogue,unique_root=owner.unique_solution,technique='aic')['state'],'PASS');later=prior.audit(e,catalogue=catalogue,unique_root=owner.unique_solution,technique='grouped-aic',max_seconds=10);self.assertEqual(later['state'],'REJECT');self.assertEqual(later['witness']['technique'],'aic')
 def test_a_known_earlier_refutation_rejects_before_unneeded_enumeration(self):
  e=self.cases()[0]['example'];catalogue=json.loads((ROOT/'learn/curriculum.json').read_bytes());w=prior.emit('aic',set(map(tuple,e['targets'])))
  def deductions(*args,**kw):yield w;raise TimeoutError('An already rejected example needs no further enumeration')
  with patch.object(prior,'deductions',deductions):answer=prior.audit(e,catalogue=catalogue,unique_root=owner.unique_solution,technique='grouped-aic')
  self.assertEqual(answer['state'],'REJECT');self.assertEqual(answer['matchingTargets'],e['targets'])
if __name__=='__main__':unittest.main()
