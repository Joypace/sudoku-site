"""PRIVATE portable actual-XW2 contract tests; no Core/Native/solver jobs."""
from pathlib import Path
import copy,importlib.util,json,sys,unittest
HERE=Path(__file__).resolve().parent
SITE=HERE.parent
sys.path.insert(0,str(SITE/'tools'))
import next_production_timeline_v2 as contract
import validate_lessons as owner

def require(ok,why):
 if not ok:raise ValueError(why)
class Timeline(unittest.TestCase):
 def setUp(self):self.f=json.loads((HERE/'fixtures/xwing2_production_v2.json').read_bytes())
 def validate(self):return contract.validate(self.f['scenario'],self.f['example'],self.f['source'],require,position=owner.advanced_position)
 def anchor(self):self.f['example']['productionTimelineSHA256']=contract.canonical_sha256(self.f['source']['productionTimeline'])
 def test_actual_accepted_xwing2_positive_immutable(self):
  before=copy.deepcopy(self.f);self.validate();self.assertEqual(self.f,before)
 def test_raw_cell_coverage_cannot_replace_first_base(self):
  self.f['source']['coverage']['kind']='founder-candidates'
  with self.assertRaisesRegex(ValueError,'coverage'):self.validate()
 def test_wrong_genuine_premise_order_rejected_even_with_rehashed_timeline(self):
  t=self.f['source']['productionTimeline'];t['inspections'].reverse();self.anchor()
  with self.assertRaises(ValueError):self.validate()
 def test_typed_coordinates_and_status_indices(self):
  for bad in [True,1.0]:
   self.setUp();self.f['source']['productionTimeline']['actions'][0]['statusIndex']=bad;self.anchor()
   with self.subTest(bad=bad),self.assertRaises(ValueError):self.validate()
 def test_no_second_guess_or_hidden_note_change(self):
  t=self.f['source']['productionTimeline'];i=next(i for i,a in enumerate(t['actions']) if a['op']=='forced');t['actions'][i]['op']='guess';self.anchor()
  with self.assertRaises(ValueError):self.validate()
  self.setUp();t=self.f['source']['productionTimeline'];t['checkpoints'][-1]['state']['boards'][0]['notes'][0]=False;self.anchor()
  with self.assertRaises(ValueError):self.validate()
 def test_no_injected_fill_or_lost_guest_overlay(self):
  for key in ['fills','overlays']:
   self.setUp();b=self.f['source']['productionTimeline']['checkpoints'][-1]['state']['boards'][0]
   if key=='fills':b[key][0]=0
   else:b[key].pop()
   self.anchor()
   with self.subTest(key=key),self.assertRaises(ValueError):self.validate()
 def test_no_short_premise_or_final_hold(self):
  self.f['source']['productionTimeline']['inspections'][0]['viewEndUs']=self.f['source']['productionTimeline']['inspections'][0]['observedStartUs']+499999;self.anchor()
  with self.assertRaises(ValueError):self.validate()
  self.setUp();self.f['source']['handDeparture']['hiddenUs']=self.f['source']['productionTimeline']['durationMs']*1000-2999999
  with self.assertRaises(ValueError):self.validate()
 def test_original_profiles_all_nine_and_hidden_extras(self):
  # These are raw owning-candidate checks, not native qualification of pending8.
  rows=json.loads((HERE/'fixtures/original_next_profiles_v2.json').read_bytes())
  self.assertEqual(len(rows),9)
  for r in rows:
    e=copy.deepcopy(r['example']);e['slug']=r['slug']
    coverage,inspections,branches,targets,_,_=contract.profile(e,owner.advanced_position,require)
    self.assertEqual(coverage,r['coverage']);self.assertEqual(inspections,r['inspections']);self.assertEqual(branches,r['branches']);self.assertEqual(targets,r['targets'])
  r=next(r for r in rows if r['slug']=='hidden-triple' and r['index']==2);e=r['example'];e['slug']='hidden-triple';_,_,branches,_,_,cs=contract.profile(e,owner.advanced_position,require)
  self.assertEqual(cs[76],{1,5,9});self.assertEqual(branches[0][1],[72,5]);self.assertEqual(branches[1][2],[76,5])
if __name__=='__main__':unittest.main()
