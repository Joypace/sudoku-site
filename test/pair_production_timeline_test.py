"""Portable tests: only the sibling module and included story/state JSON fixture."""
from pathlib import Path
import copy,json,unittest
import importlib.util
spec=importlib.util.spec_from_file_location('pair_production_timeline',Path(__file__).resolve().parents[1]/'tools/pair_production_timeline.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
canonical_sha256,validate=module.canonical_sha256,module.validate
FIXTURE=Path(__file__).parent/'fixtures/naked_pair_production_1.json'
def require(ok,message):
    if not ok:raise ValueError(message)
class PairTimeline(unittest.TestCase):
    def setUp(self):
        d=json.loads(FIXTURE.read_text());self.scenario=d['scenario'];self.example=d['example'];self.timeline=d['timeline']
    def check(self,*,anchor=True):
        if anchor:self.example['productionTimelineSHA256']=canonical_sha256(self.timeline)
        return validate(self.scenario,self.example,{'productionTimeline':self.timeline},require)
    def reject(self,change,pattern):
        old=copy.deepcopy((self.scenario,self.example,self.timeline));change()
        with self.assertRaisesRegex(ValueError,pattern):self.check()
        self.scenario,self.example,self.timeline=old
    def test_real_portable_story_positive(self):
        self.assertIs(self.check(),self.timeline)
    def test_anchor_and_c6_separation(self):
        self.check();self.timeline['durationMs']+=1
        with self.assertRaisesRegex(ValueError,'anchor mismatch'):self.check(anchor=False)
        self.check();source={'capture':{'unchanged':'six-key owning contract external'},'productionTimeline':self.timeline};prior=copy.deepcopy(source)
        validate(self.scenario,self.example,source,require);self.assertEqual(source,prior)
    def test_typed_times_and_metadata(self):
        for value in [True,1.0,'1']:
            self.reject(lambda:self.timeline.update(schema=value),'schema')
            self.reject(lambda:self.timeline['actions'][0].update(startUs=value),'chronology')
            self.reject(lambda:self.timeline['checkpoints'][0]['state'].update(boardCount=value),'board count')
        self.reject(lambda:self.timeline.update(extra=True),'Exact pair timeline')
    def test_two_sequential_full_cell_premises(self):
        self.reject(lambda:self.timeline['reveals'].pop(),'Two real sequential')
        self.reject(lambda:self.timeline['reveals'][0]['frames'].append([7,7,1,1]),'incomplete')
        self.reject(lambda:self.timeline['reveals'][0]['labels'].pop(),'incomplete')
        self.reject(lambda:self.timeline['reveals'][0].update(cell=70),'incomplete')
        self.reject(lambda:self.timeline['reveals'][0].update(viewEndUs=self.timeline['reveals'][0]['observedStartUs']+499999),'500ms')
        self.reject(lambda:self.timeline['reveals'][1].update(observedStartUs=self.timeline['reveals'][0]['viewEndUs']-1),'successive|500ms')
        self.reject(lambda:self.timeline['reveals'][0].update(matchedActionIndex=0),'differs')
    def test_typed_reveal_coordinates_and_indices(self):
        for value in [True,7.0]:
            self.reject(lambda:self.timeline['reveals'][0]['frames'][0].__setitem__(0,value),'Typed reveal')
            self.reject(lambda:self.timeline['reveals'][0].update(matchedActionIndex=value),'Typed matched')
        self.reject(lambda:self.timeline['actions'][0].update(statusIndex=324),'Typed actual status')
    def test_exact_recipe_no_extra_guess_missing_target_or_reorder(self):
        indices=[i for i,a in enumerate(self.timeline['actions']) if a['op']!='statusTap'];a,b=indices[0:2]
        self.reject(lambda:self.timeline['actions'][a].update(target=2),'projection')
        self.reject(lambda:(self.timeline['actions'][indices[2]].update(op='guess'),self.timeline['checkpoints'][indices[2]+1].update(phase='guess')),'projection')
        self.reject(lambda:self.timeline['actions'][-1]['choice'].__setitem__(1,9),'projection')
        self.reject(lambda:self.timeline['actions'][-1].update(unrequested=True),'Exact semantic')
        self.reject(lambda:self.timeline['actions'].__setitem__(slice(a,b+1),list(reversed(self.timeline['actions'][a:b+1]))),'chronology|projection|checkpoint')
    def test_owning_intent_direction_and_target_binding(self):
        effect=next(f for f in self.scenario['frames'] if f['do']=='ready')
        self.reject(lambda:effect.update(digit=2),'founding digit')
    def test_quick_note_delay_and_overlay_host_are_exactly_typed(self):
        for value in [True,440.0,999]:
            self.reject(lambda:next(f for f in self.scenario['frames'] if 'inputDelay' in f).update(inputDelay=value),'input delay')
        for value in [True,1.0]:
            self.reject(lambda:next(f for f in self.scenario['frames'] if f['do']=='move' and f['at']['part']=='slot')['at'].update(slot=value),'overlay destination')
    def test_owning_expectations_are_not_weakened(self):
        self.reject(lambda:self.scenario['expected'].update(validSlots=[0,1]),'expected-state')
        self.reject(lambda:self.scenario['expected'].update(boards=3.0),'expected-state')
        self.reject(lambda:self.scenario['expected']['notes'].pop(),'expected-state')
        self.reject(lambda:self.scenario['expected']['overlays'].reverse(),'expected-state')
    def test_monotonic_stretch_and_learning_duration(self):
        i=next(i for i,a in enumerate(self.timeline['actions']) if a['op']=='copy')
        self.reject(lambda:self.timeline['actions'][i].update(scheduleShiftUs=self.timeline['actions'][i]['scheduleShiftUs']+1),'stretch')
        self.reject(lambda:self.timeline['actions'][i].update(latenessUs=999),'timing shift')
        self.reject(lambda:self.timeline.update(durationMs=46180),'chronology|window|duration|time')
    def test_snapshot_types_and_warning_denials(self):
        for value in [1,1.0]:
            self.reject(lambda:self.timeline['checkpoints'][-1]['state']['boards'][0]['notes'].__setitem__(0,value),'boolean notes')
            self.reject(lambda:self.timeline['checkpoints'][-1]['state']['boards'][0].update(valid=value),'remain valid')
        self.reject(lambda:self.timeline['checkpoints'][-1]['state']['boards'][0]['warnings'].update(crowded=1),'Warning-free')
        self.reject(lambda:self.timeline['checkpoints'][-1]['state'].update(canRedo=True),'history')
    def test_root_and_guest_exact_state_transitions(self):
        self.reject(lambda:self.timeline['checkpoints'][1]['state']['boards'][0]['notes'].__setitem__(0,False),'initial state')
        self.reject(lambda:self.timeline['checkpoints'][-1]['state']['boards'][0]['fills'].__setitem__(65,0),'fills/notes')
        self.reject(lambda:self.timeline['checkpoints'][-1]['state']['boards'][1]['notes'].__setitem__(0,False),'fills/notes')
        self.reject(lambda:self.timeline['checkpoints'][-1]['state']['boards'][0]['notes'].__setitem__(0,False),'fills/notes')
        self.reject(lambda:self.timeline['checkpoints'][-1]['state']['boards'][2].update(host=None),'fills/notes')
        self.reject(lambda:self.timeline['checkpoints'][-1]['state']['boards'][0]['overlays'].pop(),'fills/notes')
    def test_checkpoints_cannot_escape_action_windows(self):
        self.reject(lambda:self.timeline['checkpoints'][1].update(timeUs=self.timeline['actions'][1]['startUs']+1),'window')
        self.reject(lambda:self.timeline['checkpoints'][-1].update(step=True),'Typed checkpoint')
if __name__=='__main__':unittest.main()
