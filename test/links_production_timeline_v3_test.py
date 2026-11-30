"""Portable actual-Sky1 contract tests; no SDK/Core/Native/browser jobs."""
from pathlib import Path
import copy,json,sys,unittest
HERE=Path(__file__).resolve().parent
SITE=HERE.parent
sys.path.insert(0,str(SITE/'tools'))
import links_production_timeline_v3 as contract
import validate_lessons as owner

def require(ok,why):
 if not ok:raise ValueError(why)

class Timeline(unittest.TestCase):
 def setUp(self):self.f=json.loads((HERE/'fixtures/skyscraper1_production_v3.json').read_bytes())
 def validate(self):return contract.validate(self.f['scenario'],self.f['example'],self.f['source'],require,position=owner.advanced_position)
 def anchor(self):self.f['example']['productionTimelineSHA256']=contract.canonical_sha256(self.f['source']['productionTimeline'])
 def test_actual_accepted_skyscraper1_positive_immutable(self):
  before=copy.deepcopy(self.f);owner.PROOFS['skyscraper'](self.f['example']);self.validate();self.assertEqual(self.f,before)
 def test_all_nine_original_profiles_exact(self):
  rows=json.loads((HERE/'fixtures/original_links_profiles_v3.json').read_bytes());self.assertEqual(len(rows),9)
  for r in rows:
   e=copy.deepcopy(r['example']);e['slug']=r['slug'];owner.PROOFS[r['slug']](e)
   coverage,inspections,branches,targets,_,_=contract.profile(e,owner.advanced_position,require)
   self.assertEqual((coverage,inspections,branches,targets),(r['coverage'],r['inspections'],r['branches'],r['targets']))
 def test_zero_tail_has_no_padded_fill(self):
  e=self.f['example'];e['branches'][1].append([4,9])
  with self.assertRaisesRegex(ValueError,'zero/two'):contract.profile(e,owner.advanced_position,require)
 def test_sky_direct_digit_and_named_tail_roles(self):
  e=self.f['example'];e['branches']=[[[40,4]],[[40,9],[4,9],[27,9]]]
  with self.assertRaisesRegex(ValueError,'direct-digit'):contract.profile(e,owner.advanced_position,require)
  self.setUp();self.f['example']['branches'][0][1]=[7,9]
  with self.assertRaisesRegex(ValueError,'named link'):contract.profile(self.f['example'],owner.advanced_position,require)
 def test_coverage_is_founder_candidates_not_first_base(self):
  self.f['source']['coverage']['kind']='first-base-two-position-one-forced-tail'
  with self.assertRaisesRegex(ValueError,'coverage'):self.validate()
 def test_wrong_genuine_premise_order_even_when_rehashed(self):
  self.f['source']['productionTimeline']['inspections'].reverse();self.anchor()
  with self.assertRaises(ValueError):self.validate()
 def test_exact_int_profile_and_recorded_index_types(self):
  for bad in [True,1.0]:
   self.setUp();self.f['source']['productionTimeline']['actions'][0]['statusIndex']=bad;self.anchor()
   with self.subTest(bad=bad),self.assertRaises(ValueError):self.validate()
   self.setUp();self.f['example']['pattern']['links'][0][0]=bad
   with self.subTest(profile=bad),self.assertRaises(ValueError):contract.profile(self.f['example'],owner.advanced_position,require)
 def test_second_guess_or_panel_cannot_replace_actual_forced(self):
  for op in ['guess','panelDigitHold']:
   self.setUp();a=next(a for a in self.f['source']['productionTimeline']['actions']if a['op']=='forced');a['op']=op;self.anchor()
   with self.subTest(op=op),self.assertRaises(ValueError):self.validate()
 def test_full_notes_and_raw_initial_no_setup(self):
  for initial in [True,False]:
   self.setUp();cps=self.f['source']['productionTimeline']['checkpoints'];cp=cps[0]if initial else cps[-1];cp['state']['boards'][0]['notes'][0]=False;self.anchor()
   with self.subTest(initial=initial),self.assertRaises(ValueError):self.validate()
 def test_direct_guest_no_hidden_fill_and_overlay_not_lost(self):
  for mode in ['fill','overlay']:
   self.setUp();b=self.f['source']['productionTimeline']['checkpoints'][-1]['state']['boards']
   if mode=='fill':b[2]['fills'][4]=8
   else:b[0]['overlays'].pop()
   self.anchor()
   with self.subTest(mode=mode),self.assertRaises(ValueError):self.validate()
 def test_premise_and_final_hold_not_shortened(self):
  self.f['source']['productionTimeline']['inspections'][0]['viewEndUs']=self.f['source']['productionTimeline']['inspections'][0]['observedStartUs']+499999;self.anchor()
  with self.assertRaises(ValueError):self.validate()
  self.setUp();self.f['source']['handDeparture']['hiddenUs']=self.f['source']['productionTimeline']['durationMs']*1000-2999999
  with self.assertRaises(ValueError):self.validate()
 def test_anchors_and_mask_evidence_are_truthful(self):
  self.f['source']['recipeSHA256']='0'*64
  with self.assertRaisesRegex(ValueError,'Recipe anchor'):self.validate()
  self.setUp();self.f['source']['candidateMaskEvidence']='independently serialized native masks'
  with self.assertRaisesRegex(ValueError,'mask evidence'):self.validate()

if __name__=='__main__':unittest.main()
