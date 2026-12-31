"""Every initial note has an original-link proof; the copied moves stay exact."""
from pathlib import Path
import unittest,sys,json,copy
from collections import defaultdict,deque
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import validate_lessons as v
class ForcingChain(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.examples=json.loads((ROOT/'learn/forcing-chain/examples.json').read_bytes())
 def test_both_chain_forms_pass_the_real_public_proof_and_recorded_story(self):
  self.assertEqual({e['mode']for e in self.examples},{'verity','contradiction'})
  for n,e in enumerate(self.examples,1):
   v.PROOFS['forcing-chain'](e);scene=json.loads((ROOT/f'learn/forcing-chain/example-{n}.json').read_bytes());v.validate_starting_setup('forcing-chain',scene,e);v._forcing_stories.validate_story(scene,e,number=n,**v.forcing_arguments())
 def test_independent_original_link_closure_covers_every_actual_start(self):
  b=v._intermediate
  for e in self.examples:
   g,cs=v._forcing.position(e,v=v.forcing_context(),earlier=v._forcing_prior);strong=defaultdict(set)
   def edge(a,c):strong[a].add(c);strong[c].add(a)
   for i,ds in cs.items():
    if len(ds)==2:a,c=sorted(ds);edge((i,a),(i,c))
   for u in b.UNITS:
    for d in range(1,10):
     qs=sorted(i for i in u if d in cs.get(i,()))
     if len(qs)==2:edge((qs[0],d),(qs[1],d))
   all_notes={(i,d)for i in cs for d in cs[i]}
   def closure(start):
    yes={tuple(start)};no=set();queue=deque(yes)
    while queue:
     i,d=queue.popleft()
     for off in all_notes:
      if off==(i,d)or not(off[0]==i or off[1]==d and off[0]in b.PEERS[i]):continue
      if off in no:continue
      no.add(off)
      for on in strong[off]:
       if on not in yes:yes.add(on);queue.append(on)
    return yes,no
   p=e['pattern'];stem=p['stem']
   for d in cs[stem]:self.assertTrue(set(map(tuple,p['targets']))<=closure([stem,d])[1])
   if e['mode']=='contradiction':self.assertTrue({(stem,d)for d in cs[stem]}<=closure(p['complementaryContradiction']['assumption'])[1])
 def test_a_missing_start_changed_two_place_link_or_different_target_is_rejected(self):
  edits=[lambda e:e['pattern']['trials'].pop(),lambda e:e['pattern']['trials'][0]['links'][0]['strong'].__setitem__('digits',[1,9]),lambda e:e['pattern']['targets'][0].__setitem__(1,3),lambda e:e['pattern']['trials'][1]['moves'].append([0,1])]
  for edit in edits:
   e=copy.deepcopy(self.examples[0]);edit(e)
   with self.assertRaises((ValueError,KeyError)):v.PROOFS['forcing-chain'](e)
 def test_the_published_death_blossom_start_still_needs_earlier_cleanup(self):
  e=json.loads((ROOT/'learn/death-blossom/examples.json').read_bytes())[0]
  with self.assertRaisesRegex(ValueError,'Death Blossom remains'):v._forcing.position(e,v=v.forcing_context(),earlier=v._forcing_prior)
 def test_exact_core_checkpoints_reject_extra_warnings_and_hidden_fills(self):
  for edit in [lambda e:e['coreCheckpoints']['initial']['boards'][0]['fills'].__setitem__(0,(e['coreCheckpoints']['initial']['boards'][0]['fills'][0]+1)%9),lambda e:e['coreCheckpoints']['copy-1-result']['boards'][1]['warnings'].__setitem__('uniqueness',1),lambda e:e['coreCheckpoints']['final']['boards'][0]['notes'].__setitem__(0,not e['coreCheckpoints']['final']['boards'][0]['notes'][0])]:
   e=copy.deepcopy(self.examples[0]);edit(e)
   with self.assertRaises(ValueError):v.PROOFS['forcing-chain'](e)
 def test_recording_rejects_missing_fills_delayed_opening_bubble_and_forced_highlights(self):
  e=self.examples[0];scene=json.loads((ROOT/'learn/forcing-chain/example-1.json').read_bytes())
  def fill_highlight(c):
   f=next(q for q in c['frames']if q.get('count')==2);c['presentation']['focus'].append({'start':f['time']-500,'duration':1400,'shape':'rect','target':f['at'],'from':6,'to':2})
  for edit in [lambda c:c['frames'].remove(next(q for q in c['frames']if q.get('count')==2)),lambda c:c['presentation']['captions'][0].__setitem__('start',501),fill_highlight]:
   c=copy.deepcopy(scene);edit(c)
   with self.assertRaises(ValueError):v._forcing_stories.validate_story(c,e,number=1,**v.forcing_arguments())
if __name__=='__main__':unittest.main()
