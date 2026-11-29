"""Contract fixtures, not native qualification. No private receipt dependencies."""
import copy
import unittest
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('forced_timeline',Path(__file__).resolve().parents[1]/'tools/forced_production_timeline.py')
rule=importlib.util.module_from_spec(spec);spec.loader.exec_module(rule)

def require(ok,message):
    if not ok:raise ValueError(message)

def fixture():
    grid='0'+'123456789'*8+'12345678'
    q=[0,0,9];frames=[[0,0,1,9]]
    before={'slot':0,'host':None,'overlays':[],'fills':[int(c)-1 for c in grid],
            'notes':[True]*729,'status':'definite','valid':True,'singles':1,
            'warnings':dict.fromkeys(['starving','crowded','uniqueness','conflict','warningCells','conflictGroups'],0),
            'crowdedConstraints':[],'starvingConstraints':[],'uniquenessGroups':[]}
    initial=dict(boards=[before],boardCount=1,displaySlot=0,canUndo=False,canRedo=False,redo=None)
    post=copy.deepcopy(initial);post['canUndo']=True;post['boards'][0]['fills'][0]=8
    post['boards'][0]['status']='solved';post['boards'][0]['singles']=0
    scenario=dict(grid=grid,style='chill',setup=[],presentation={'duration':12500,'choiceReveal':{'start':500,'frames':frames,'labels':[q]}},
                  frames=[{'do':'hover','time':7400},{'do':'tap','time':8100,'count':2,'at':{'part':'cell','cell':q[:2]}}])
    timeline=dict(schema=1,scenarioSHA256='a'*64,durationMs=12500,
        actions=[dict(op='statusTap',startUs=700000,endUs=900000,statusIndex=0,frames=frames,labels=[q]),
                 dict(op='forcedDoubleTap',startUs=8100000,endUs=8400000,choice=q)],
        reveal=dict(requestedStartMs=500,actualStartUs=900000,actualEndUs=1400000,frames=frames,labels=[q]),
        checkpoints=[dict(phase='initial',timeUs=0,state=initial),dict(phase='reveal',timeUs=900000,state=copy.deepcopy(initial)),
                     dict(phase='postFill',timeUs=8400000,state=post)])
    example=dict(slug='full-house',grid=grid,cell=0,digit=9,scenarioSHA256='a'*64)
    source={'productionTimeline':timeline}
    return scenario,example,source

class Timeline(unittest.TestCase):
    def setUp(self):self.scenario,self.example,self.source=fixture()
    @property
    def t(self):return self.source['productionTimeline']
    def check(self, reanchor=True):
        if reanchor:self.example['productionTimelineSHA256']=rule.canonical_sha256(self.t)
        return rule.validate(self.scenario,self.example,self.source,require)
    def test_delayed_actual_reveal_and_solved_are_valid(self):
        self.check()
        self.assertEqual(self.t['reveal']['requestedStartMs'],500)
        self.assertEqual(self.t['reveal']['actualStartUs'],900000)
    def test_canonical_hash_and_unanchored_mutation(self):
        self.check();self.t['durationMs']+=1
        with self.assertRaisesRegex(ValueError,'anchor'):self.check(False)
        self.assertEqual(rule.canonical_sha256({'b':2,'a':1}),rule.canonical_sha256({'a':1,'b':2}))
    def test_complete_324_status_candidate_walk_then_one_fill(self):
        tap=self.t['actions'][0]
        taps=[dict(copy.deepcopy(tap),statusIndex=i,startUs=700000+i*1000,endUs=701000+i*1000) for i in range(324)]
        self.t['actions']=taps+[self.t['actions'][-1]]
        self.t['reveal'].update(actualStartUs=taps[-1]['endUs'],actualEndUs=taps[-1]['endUs']+500000)
        self.t['checkpoints'][1]['timeUs']=taps[-1]['endUs']
        self.check()
        self.t['actions'][-2]['statusIndex']=324
        with self.assertRaisesRegex(ValueError,'status index'):self.check()
        self.t['actions'][-2]['statusIndex']=323
        self.t['actions'].insert(0,copy.deepcopy(taps[0]))
        with self.assertRaisesRegex(ValueError,'Status prefix'):self.check()
    def test_times_view_duration_and_order(self):
        mutations=[lambda t:t['actions'][-1].update(startUs=8099999),
                   lambda t:t['reveal'].update(actualEndUs=1399999),
                   lambda t:t['actions'][0].update(endUs=0),
                   lambda t:t['checkpoints'][1].update(timeUs=899999),
                   lambda t:t['checkpoints'][2].update(timeUs=8399999),
                   lambda t:t.update(durationMs=True),
                   lambda t:t['actions'][0].update(startUs=700000.0)]
        for mutate in mutations:
            self.setUp();mutate(self.t)
            with self.assertRaises(ValueError):self.check()
    def test_no_extra_mutation_or_wrong_cell(self):
        for op in ['guess','strike','copy','forcedDoubleTap']:
            self.setUp();self.t['actions'].insert(0,dict(self.t['actions'][0],op=op))
            with self.assertRaises(ValueError):self.check()
        self.setUp();self.t['actions'][-1]['choice']=[0,1,9]
        with self.assertRaises(ValueError):self.check()
    def test_typed_premise_and_actual_status_source(self):
        for value in [True,0.0]:
            self.setUp();self.t['actions'][0]['frames']=copy.deepcopy(self.t['actions'][0]['frames'])
            self.t['actions'][0]['frames'][0][0]=value
            with self.assertRaises(ValueError):self.check()
        self.setUp();self.t['actions'][0]['labels']=[[0,0,8]]
        with self.assertRaises(ValueError):self.check()
    def test_reveal_must_preserve_entire_snapshot(self):
        for key,value in [('notes',[False]*729),('fills',[0]*81)]:
            self.setUp();self.t['checkpoints'][1]['state']['boards'][0][key]=value
            with self.assertRaises(ValueError):self.check()
        self.setUp();self.t['checkpoints'][1]['state']['canUndo']=True
        with self.assertRaises(ValueError):self.check()
    def test_post_only_target_and_complete_state_types(self):
        changes=[lambda b:b['fills'].__setitem__(1,8),lambda b:b['fills'].__setitem__(0,True),
                 lambda b:b.update(notes=[True]*728),lambda b:b['notes'].__setitem__(0,1),
                 lambda b:b.update(slot=False),lambda b:b.update(valid=False),
                 lambda b:b['warnings'].update(crowded=True),lambda b:b.update(host=0)]
        for mutate in changes:
            self.setUp();mutate(self.t['checkpoints'][2]['state']['boards'][0])
            with self.assertRaises(ValueError):self.check()
    def test_intent_and_schema_remain_strict(self):
        for mutate in [lambda:self.scenario.update(setup=[{}]),lambda:self.scenario.update(style='dilemma'),
                       lambda:self.scenario['frames'][-1].update(count=True),lambda:self.t.update(extra='receipt-path'),
                       lambda:self.t.update(scenarioSHA256='b'*64)]:
            self.setUp();mutate()
            with self.assertRaises(ValueError):self.check()

if __name__=='__main__':unittest.main()
