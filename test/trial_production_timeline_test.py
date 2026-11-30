"""Portable actual-record regressions; no SDK/private path or candidate engine."""
from pathlib import Path
import copy
import json
import unittest
import importlib.util
spec=importlib.util.spec_from_file_location('trial_timeline',Path(__file__).resolve().parents[1]/'tools/trial_production_timeline.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
validate,profile,canonical_sha256=module.validate,module.profile,module.canonical_sha256

FIXTURE = Path(__file__).parent/'fixtures/trial_production_pointing_3.json'

def require(ok, message):
    if not ok:raise ValueError(message)

def position_from(example, masks):
    return list(map(int, example['grid'])), [], {
        i: {d for d in range(1, 10) if mask & (1 << (d-1))}
        for i, mask in enumerate(masks) if example['grid'][i] == '0'}

class Timeline(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads(FIXTURE.read_text());self.a=self.fixture['actual']
        self.s=self.a['scenario'];self.e=self.a['example'];self.source=self.a['source'];self.t=self.source['productionTimeline']
    def check(self, anchor=True):
        if anchor:self.e['productionTimelineSHA256']=canonical_sha256(self.t)
        return validate(self.s,self.e,self.source,require,position=lambda e:position_from(e,self.a['rootMasks']))
    def reject(self, mutate, pattern='.'):
        self.setUp();mutate()
        with self.assertRaisesRegex(ValueError,pattern):self.check()
    def test_actual_pointing_triple_with_three_native_guests(self):
        self.assertIs(self.check(),self.t)
        self.assertEqual(self.t['inspections'][0]['kind'],'panelDigitHold')
        self.assertEqual(self.t['checkpoints'][-1]['state']['boardCount'],4)
    def test_all_fifteen_profile_intents_without_gui_selector(self):
        for row in self.fixture['profiles']:
            with self.subTest(slug=row['example']['slug']):
                result=profile(row['example'],lambda e:position_from(e,row['rootMasks']),require)
                for actual,key in zip(result,['coverage','inspections','branches','targets']):self.assertEqual(actual,row['expected'][key])
    def test_coverage_distinguishes_permutations_from_raw_founders(self):
        modes={r['example']['slug']:r['expected']['coverage']['kind'] for r in self.fixture['profiles']}
        self.assertEqual(modes['hidden-pair'],'hidden-pair-permutations')
        self.assertEqual(modes['pointing'],'unit-digit-places')
        self.assertEqual(modes['locked-triple'],'founder-candidates')
        self.reject(lambda:self.source['coverage'].update(kind='founder-candidates'),'coverage')
    def test_separate_timeline_recipe_and_scenario_anchors(self):
        self.check();self.t['durationMs']+=1
        with self.assertRaisesRegex(ValueError,'anchor'):self.check(False)
        self.reject(lambda:self.source.update(recipeSHA256='0'*64),'Recipe anchor')
        self.reject(lambda:self.t.update(scenarioSHA256='0'*64),'anchor')
    def test_no_fake_unit_frame_in_boardwide_map(self):
        self.reject(lambda:self.t['inspections'][0].update(frames=[[6,3,3,3]]),'Exact inspection')
        self.reject(lambda:self.t['inspections'][0].update(relevantChoices=[[75,7],[76,7]]),'descriptor')
    def test_every_actual_held_map_frame_is_complete_and_continuous(self):
        for field,value in [('mappedLabel',5),('contactDown',False),('asked',False),('highlightedNotes',[]),('peerFills',[])]:
            self.reject(lambda:self.t['inspections'][0]['marks'][4].update({field:value}),'map|held digit')
        self.reject(lambda:self.t['inspections'][0]['marks'][4].update(frame=999),'gap')
        self.reject(lambda:self.t['inspections'][0]['marks'].pop(),'18 continuous')
        self.reject(lambda:self.t['inspections'][0].update(viewEndUs=self.t['inspections'][0]['observedStartUs']+499999),'500ms')
    def test_typed_masks_no_forged_notes_or_fill_during_panel(self):
        for value in [True,1.0,'1']:
            self.reject(lambda:self.t['inspections'][0]['marks'][0]['candidateMasks']['0'].__setitem__(0,value),'nine-bit')
        self.reject(lambda:self.t['inspections'][0]['marks'][0]['state']['boards'][0]['notes'].__setitem__(0,False),'state/masks')
        self.reject(lambda:self.t['inspections'][0]['releasedState']['boards'][0]['fills'].__setitem__(0,1),'hold/release')
        self.reject(lambda:self.t['inspections'][0].update(releasedMappedLabel=6),'hold/release')
    def test_exact_physical_recipe_and_three_overlay_ownership(self):
        self.reject(lambda:self.t['actions'][-1]['choice'].__setitem__(1,8),'projection')
        i=next(i for i,a in enumerate(self.t['actions']) if a['op']=='overlay')
        self.reject(lambda:self.t['actions'][i].update(target=1),'projection')
        self.reject(lambda:self.t['checkpoints'][-1]['state']['boards'][3].update(host=None),'exact recipe')
        self.reject(lambda:self.t['checkpoints'][-1]['state']['boards'][0]['notes'].__setitem__(0,False),'exact recipe')
    def test_boolean_and_float_cannot_impersonate_integers(self):
        for value in [True,1.0,'1']:
            self.reject(lambda:self.t.update(schema=value),'schema')
            self.reject(lambda:self.t['checkpoints'][0]['state'].update(boardCount=value),'board count')
            self.reject(lambda:self.t['inspections'][0].update(matchedActionIndex=value),'matched action')
        self.reject(lambda:self.t['checkpoints'][-1]['state']['boards'][0]['warnings'].update(crowded=True),'warning-free')
    def test_monotonic_stretch_checkpoint_windows_and_final_hide(self):
        i=next(i for i,a in enumerate(self.t['actions']) if a['op']=='copy')
        self.reject(lambda:self.t['actions'][i].update(scheduleShiftUs=999),'stretch')
        self.reject(lambda:self.t['checkpoints'][i+1].update(timeUs=0),'window')
        self.reject(lambda:self.source['handDeparture'].update(pointerDown=True),'retained proof')
        self.reject(lambda:self.source['handDeparture'].update(hiddenUs=self.t['durationMs']*1000),'retained proof')
    def test_owning_quick_stroke_and_expected_states_are_preserved(self):
        for value in [True,440.0,999]:
            self.reject(lambda:next(f for f in self.s['frames'] if 'inputDelay' in f).update(inputDelay=value),'quick-note')
        self.reject(lambda:next(f for f in self.s['frames'] if f['do']=='move' and f['at']['part']=='slot')['at'].update(slot=True),'overlay host')
        self.reject(lambda:self.s['expected']['notes'].pop(),'Owning expectation')
        self.reject(lambda:self.s['expected'].update(boards=4.0),'Owning expectation')
    def test_no_hidden_setup_or_overstated_candidate_measurements(self):
        self.reject(lambda:self.s.update(setup=[{}]),'no-setup')
        self.reject(lambda:self.source.update(candidateMaskEvidence='all Core tables are native measurements'),'candidate-mask')

if __name__=='__main__':unittest.main()
