"""Count the chain's legal assignments and reject hidden or incomplete stories."""
from pathlib import Path
from itertools import combinations,product
import unittest,sys,json,copy,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as v

class ALSChain(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.examples=json.loads((ROOT/'learn/als-chain/examples.json').read_bytes())
 def test_production_gate_accepts_each_recorded_story_and_exact_prepared_start(self):
  for n,e in enumerate(self.examples,1):
   v.PROOFS['als-chain'](e);scene=json.loads((ROOT/f'learn/als-chain/example-{n}.json').read_bytes());v.validate_starting_setup('als-chain',scene,e);v._alschain_stories.validate_story(scene,e,**v.als_chain_arguments(),number=n)
 def test_every_legal_local_assignment_uses_one_of_the_chain_ends(self):
  b=v._intermediate
  for e in self.examples:
   _,cs=v._alschain_start.position(e,base=b,quality=v._alsxy_quality,prior=v._expert_prior);p=e['pattern'];cells=sorted(set().union(*(set(q['cells'])for q in p['groups'])));legal=0
   for values in product(*(cs[i]for i in cells)):
    a=dict(zip(cells,values))
    if any(a[i]==a[j]and j in b.PEERS[i]for i,j in combinations(cells,2)):continue
    legal+=1;self.assertTrue(any(a[i]==p['z']for i in p['groups'][0]['cells']+p['groups'][3]['cells']))
    for i,d in e['targets']:self.assertTrue(any(a[j]==d and j in b.PEERS[i]for j in cells))
   self.assertGreater(legal,0)
 def test_altered_chain_or_incomplete_cases_cannot_be_published(self):
  edits=[lambda e:e['pattern']['groups'][1]['digits'].pop(),lambda e:e['pattern']['links'].__setitem__(1,e['pattern']['links'][0]),lambda e:e['targets'].pop(),lambda e:e['trials'].pop(),lambda e:e['trials'][-1]['events'].pop(),lambda e:e['branchCoverage']['noneAssumption'].pop()]
  for edit in edits:
   e=copy.deepcopy(self.examples[0]);edit(e)
   with self.assertRaises(ValueError):v.PROOFS['als-chain'](e)
 def test_earlier_group_proof_must_rederive_its_exact_live_removal(self):
  e=self.examples[0];_,cs=v._alschain_start.position(e,base=v._intermediate,quality=v._alsxy_quality,prior=v._expert_prior)
  w=next(s for s in e['startingCleanup']if'completeALSProof'in s);bad=copy.deepcopy(e);step=next(s for s in bad['startingCleanup']if'completeALSProof'in s);step['completeALSProof']['A']['digits'].pop()
  with self.assertRaises(ValueError):v.PROOFS['als-chain'](bad)
  bad=copy.deepcopy(e);bad['startingCleanup'][-1]['eliminations'][0][1]=5
  with self.assertRaises(ValueError):v.PROOFS['als-chain'](bad)
  general={0:{1,3,8},1:{1,3,8},3:{1,2,6},4:{1,2,6},6:{2,4,8},7:{2,4,8},8:{7,8}};w=v._alschain_start.shorter_three(general,base=v._intermediate,quality=v._alsxy_quality,deadline=time.monotonic()+10);self.assertEqual(w['target'],[8,8]);v._alschain_start.complete_proof(w,general,base=v._intermediate,quality=v._alsxy_quality)
  for values in product(*(general[i]for i in sorted(general))):
   a=dict(zip(sorted(general),values))
   if all(a[i]!=a[j]for i,j in combinations(a,2)if j in v._intermediate.PEERS[i]):self.assertNotEqual(a[8],8)
 def test_full_core_checkpoints_reject_any_hidden_fill_note_or_warning(self):
  edits=[lambda e:e['coreCheckpoints']['initial']['boards'][0]['notes'].__setitem__(0,not e['coreCheckpoints']['initial']['boards'][0]['notes'][0]),lambda e:e['coreCheckpoints']['copy-1-result']['boards'][1]['fills'].__setitem__(0,(e['coreCheckpoints']['copy-1-result']['boards'][1]['fills'][0]+1)%9),lambda e:e['coreCheckpoints']['copy-2-result']['boards'][2]['warnings'].__setitem__('uniqueness',1),lambda e:e['coreCheckpoints']['final']['boards'].pop()]
  for edit in edits:
   e=copy.deepcopy(self.examples[0]);edit(e)
   with self.assertRaises(ValueError):v._alschain.validate_checkpoints(e,base=v._intermediate)
 def test_story_cannot_remove_a_link_or_add_a_fill_or_hide_setup(self):
  e=self.examples[0];scene=json.loads((ROOT/'learn/als-chain/example-1.json').read_bytes())
  changed=copy.deepcopy(scene);down=next(k for k,f in enumerate(changed['frames'])if f.get('inputDelay')==440);up=next(k for k in range(down+1,len(changed['frames']))if changed['frames'][k]['do']=='up');del changed['frames'][down:up+1]
  with self.assertRaises(ValueError):v._alschain_stories.validate_story(changed,e,**v.als_chain_arguments(),number=1)
  changed=copy.deepcopy(scene);changed['frames'].append({'do':'tap','at':{'part':'cell','cell':[0,0]},'count':2,'time':100000})
  with self.assertRaises(ValueError):v._alschain_stories.validate_story(changed,e,**v.als_chain_arguments(),number=1)
  changed=copy.deepcopy(scene);changed['setup'].append({'id':'FILL','choice':{'row':0,'col':0,'label':1},'slot':0})
  with self.assertRaises(ValueError):v.validate_starting_setup('als-chain',changed,e)

if __name__=='__main__':unittest.main()
