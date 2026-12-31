"""The central alternatives must each lock a real group and remove every target."""
from pathlib import Path
from itertools import product
import unittest,sys,json,copy,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as v

class DeathBlossom(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.examples=json.loads((ROOT/'learn/death-blossom/examples.json').read_bytes())
 def test_every_recorded_example_passes_the_actual_public_proof_story_and_setup_gate(self):
  for n,e in enumerate(self.examples,1):
   v.PROOFS['death-blossom'](e);scene=json.loads((ROOT/f'learn/death-blossom/example-{n}.json').read_bytes());v.validate_starting_setup('death-blossom',scene,e);v._death_stories.validate_story(scene,e,**v.death_arguments(),number=n)
 def test_every_legal_assignment_of_each_selected_group_uses_the_common_number(self):
  b=v._intermediate
  for e in self.examples:
   _,cs=v._death_start.position(e,base=b,quality=v._alsxy_quality,prior=v._expert_prior,four=v._death_four);p=e['pattern'];stem=p['stem'];self.assertEqual([q['link']for q in p['petals']],sorted(cs[stem]))
   for petal in p['petals']:
    cells=petal['group']['cells'];d=petal['link'];allowed={i:cs[i]-({d}if stem in b.PEERS[i]else set())for i in cells};legal=0
    for values in product(*(allowed[i]for i in cells)):
     if len(set(values))!=len(values):continue
     legal+=1;assignment=dict(zip(cells,values));self.assertIn(p['z'],values)
     for target,z in e['targets']:self.assertTrue(any(value==z and i in b.PEERS[target]for i,value in assignment.items()))
    self.assertGreater(legal,0)
 def test_a_changed_group_missing_central_case_or_unproved_move_is_rejected(self):
  edits=[lambda e:e['pattern']['petals'].pop(),lambda e:e['pattern']['petals'][0]['group']['digits'].pop(),lambda e:e['pattern']['petals'][0].__setitem__('link',e['pattern']['petals'][1]['link']),lambda e:e['targets'].pop(),lambda e:e['trials'][0]['events'].append({'op':'guess','choice':[0,2]}),lambda e:e['branchCoverage']['choices'].pop()]
  for edit in edits:
   e=copy.deepcopy(self.examples[0]);edit(e)
   with self.assertRaises(ValueError):v.PROOFS['death-blossom'](e)
 def test_an_earlier_four_group_chain_cannot_be_presented_as_death_blossom(self):
  e=json.loads((ROOT/'learn/als-chain/examples.json').read_bytes())[0];_,cs=v._alschain_start.position(e,base=v._intermediate,quality=v._alsxy_quality,prior=v._expert_prior);p=e['pattern'];w={'kind':'general-four-als-chain','groups':p['groups'],'links':p['links'],'z':p['z'],'target':e['targets'][0]};v._death_four.prove(w,cs,base=v._intermediate,quality=v._alsxy_quality,group_check=v._death_start.group)
  wrong=copy.deepcopy(w);wrong['links'][1]=wrong['links'][0]
  with self.assertRaises(ValueError):v._death_four.prove(wrong,cs,base=v._intermediate,quality=v._alsxy_quality,group_check=v._death_start.group)
  with self.assertRaisesRegex(ValueError,'four-group'):v._death_start.position(e,base=v._intermediate,quality=v._alsxy_quality,prior=v._expert_prior,four=v._death_four)
  hidden=copy.deepcopy(self.examples[0]);hidden['startingCleanup'].append({'placement':[0,2]})
  with self.assertRaises(ValueError):v.PROOFS['death-blossom'](hidden)
 def test_full_checkpoints_reject_hidden_notes_fills_and_any_extra_warning(self):
  edits=[lambda e:e['coreCheckpoints']['initial']['boards'][0]['notes'].__setitem__(0,not e['coreCheckpoints']['initial']['boards'][0]['notes'][0]),lambda e:e['coreCheckpoints']['copy-1-result']['boards'][1]['fills'].__setitem__(0,(e['coreCheckpoints']['copy-1-result']['boards'][1]['fills'][0]+1)%9),lambda e:e['coreCheckpoints']['copy-2-result']['boards'][2]['warnings'].__setitem__('uniqueness',1),lambda e:e['coreCheckpoints']['final']['boards'].pop()]
  for edit in edits:
   e=copy.deepcopy(self.examples[0]);edit(e)
   with self.assertRaises(ValueError):v._death.validate_checkpoints(e,base=v._intermediate)
 def test_the_recording_cannot_omit_a_strike_add_a_fill_or_delay_the_opening_bubble(self):
  e=self.examples[0];scene=json.loads((ROOT/'learn/death-blossom/example-1.json').read_bytes());changed=copy.deepcopy(scene);down=next(k for k,f in enumerate(changed['frames'])if f.get('inputDelay')==440);up=next(k for k in range(down+1,len(changed['frames']))if changed['frames'][k]['do']=='up');del changed['frames'][down:up+1]
  with self.assertRaises(ValueError):v._death_stories.validate_story(changed,e,**v.death_arguments(),number=1)
  changed=copy.deepcopy(scene);changed['frames'].append({'do':'tap','at':{'part':'cell','cell':[0,0]},'count':2,'time':100000})
  with self.assertRaises(ValueError):v._death_stories.validate_story(changed,e,**v.death_arguments(),number=1)
  changed=copy.deepcopy(scene);changed['presentation']['captions'][0]['start']=501
  with self.assertRaises(ValueError):v._death_stories.validate_story(changed,e,**v.death_arguments(),number=1)

if __name__=='__main__':unittest.main()
