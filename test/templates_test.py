"""Complete enumeration and native reveal/story integration through the public validator."""
from pathlib import Path
import copy
import json
import sys
import unittest
S=Path(__file__).resolve().parents[1];sys.path.insert(0,str(S/'tools'))
import validate_lessons as v


class Templates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples=json.loads((S/'learn/templates/examples.json').read_bytes())
        cls.scene=json.loads((S/'learn/templates/example-1.json').read_bytes())

    def test_all_46656_templates_use_every_row_column_and_box_once(self):
        universe=v._templates.universe()
        self.assertEqual(len(universe),46656)
        self.assertEqual(len(set(universe)),46656)
        for cells in universe:
            self.assertEqual(len({i//9 for i in cells}),9)
            self.assertEqual(len({i%9 for i in cells}),9)
            self.assertEqual(len({i//27*3+i%9//3 for i in cells}),9)

    def test_real_public_proofs_and_every_recorded_reveal_pass(self):
        for n,e in enumerate(self.examples,1):
            v.PROOFS['templates'](e)
            scene=json.loads((S/f'learn/templates/example-{n}.json').read_bytes())
            v._templates_stories.validate_story(scene,e,number=n,**v.templates_arguments())

    def test_omitted_template_wrong_target_and_hidden_core_changes_fail(self):
        for mode in ['omitted','target','fill','note','warning','history']:
            e=copy.deepcopy(self.examples[0])
            if mode=='omitted':e['templates'].pop()
            elif mode=='target':e['targets'][0][0]=(e['targets'][0][0]+1)%81
            elif mode=='fill':
                state=e['coreCheckpoints']['initial']['boards'][0]['fills'];state[0]=(state[0]+1)%9
            elif mode=='note':
                state=e['coreCheckpoints']['initial']['boards'][0]['notes'];state[0]=not state[0]
            elif mode=='warning':e['coreCheckpoints']['final']['boards'][0]['warnings']['crowded']=1
            else:e['coreCheckpoints']['final']['canRedo']=True
            with self.subTest(mode=mode),self.assertRaises(ValueError):v.PROOFS['templates'](e)

    def test_missing_or_reordered_reveal_delayed_bubble_and_added_fill_fail(self):
        for mode in ['missing','reordered','bubble','fill']:
            scene=copy.deepcopy(self.scene)
            if mode=='missing':scene['presentation']['revealSequence'].pop(3)
            elif mode=='reordered':
                seq=scene['presentation']['revealSequence'];seq[3],seq[4]=seq[4],seq[3]
            elif mode=='bubble':scene['presentation']['captions'][0]['start']+=1000
            else:scene['expected']['slotFills']=[[0,0,0,1]]
            with self.subTest(mode=mode),self.assertRaises(ValueError):
                v._templates_stories.validate_story(scene,self.examples[0],number=1,**v.templates_arguments())

    def test_prior_net_cleanup_cannot_omit_an_original_alternative(self):
        import time
        e=self.examples[0];context=v.templates_arguments()['context'];b=v._intermediate
        g=list(map(int,e['grid']));cs={i:set(ds)for i,ds in b._candidates(g).items()}
        for step in e['startingCleanup']:
            net=step.get('completeNetProof')
            if net and net['kind']=='all-starts':
                broken=copy.deepcopy(net);broken['cases'].pop()
                with self.assertRaises(ValueError):
                    v._templates_start.nets.prove(broken,g,cs,b=b,warning=v._alsxy.warning_state)
                return
            v._templates_start.apply(step,g,cs,v=context,deadline=time.monotonic()+60)
        self.fail('The real example must exercise a retained all-starts prerequisite proof')


if __name__=='__main__':unittest.main()
