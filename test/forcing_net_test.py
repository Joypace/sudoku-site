"""Net-specific proof, necessary joins and real producer/consumer story admission."""
from pathlib import Path
import sys,json,copy,unittest,time
from unittest.mock import patch
S=Path(__file__).resolve().parents[1];sys.path.insert(0,str(S/'tools'));import validate_lessons as v
class ForcingNets(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.examples=json.loads((S/'learn/forcing-net/examples.json').read_bytes())
 def check(self,e):return v.PROOFS['forcing-net'](e)
 def test_public_examples_pass_the_real_proof_and_story_entry(self):
  for n,e in enumerate(self.examples,1):
   self.check(e);v._net_stories.validate_story(json.loads((S/f'learn/forcing-net/example-{n}.json').read_bytes()),e,number=n,**v.net_arguments())
 def test_incomplete_choices_false_support_and_wrong_reason_fail(self):
  for mode in ['case','support','reason','slug']:
   e=copy.deepcopy(self.examples[0])
   if mode=='case':e['pattern']['cases'].pop()
   elif mode=='slug':e['slug']='forcing-chain'
   else:
    node=next(n for c in e['pattern']['cases']for n in c if len(n['parents'])>=2)
    if mode=='support':node['parents'].pop()
    else:node['removed'][0]=[(node['removed'][0][0]+1)%81,node['removed'][0][1]]
   with self.subTest(mode=mode),self.assertRaises(ValueError):self.check(e)
 def test_original_unary_chains_are_not_relabelled_as_nets(self):
  e=copy.deepcopy(json.loads((S/'learn/forcing-chain/examples.json').read_bytes())[0]);context=v.forcing_context();g,cs=v._forcing.position(e,v=context,earlier=v._forcing_prior);cases=[]
  for trial in e['pattern']['trials']:
   nodes=[{'kind':'assumption','choice':trial['assumption'],'parents':[]}]
   for j,link in enumerate(trial['links'],1):
    i,d=link['on'];q=link['strong']
    if q['kind']=='cell':node={'kind':'cell','cell':i,'digit':d,'removed':[[i,x]for x in sorted(cs[i]-{d})]}
    else:node={'kind':'unit','unit':q['unit'],'digit':d,'removed':[[k,d]for k in sorted(v._intermediate.UNITS[q['unit']])if k!=i and d in cs.get(k,())]}
    nodes.append({'choice':[i,d],'parents':[j-1],**node})
   cases.append(nodes)
  data={'grid':e['grid'],'pattern':{'kind':'forced-fill-net','stem':e['pattern']['stem'],'targets':e['pattern']['targets'],'cases':cases}}
  with patch.object(v._net,'position',return_value=(g,cs)),self.assertRaisesRegex(ValueError,'unary chain is not a Forcing Net'):
   v._net.demonstrations(data,context=context,earlier=v._forcing_prior,chains=v._net_chains)
 def test_full_core_state_cannot_hide_fills_notes_history_or_extra_warnings(self):
  for key in ['fill','note','warning','history']:
   e=copy.deepcopy(self.examples[0]);state=e['coreCheckpoints']['copy-1-result']
   if key=='fill':state['boards'][1]['fills'][0]=(state['boards'][1]['fills'][0]+1)%9
   elif key=='note':state['boards'][0]['notes'][0]=not state['boards'][0]['notes'][0]
   elif key=='warning':state['boards'][1]['warnings']['crowded']=1
   else:state['canRedo']=True
   with self.subTest(key=key),self.assertRaises(ValueError):self.check(e)
 def test_delayed_opening_and_forced_fill_highlights_fail_story_admission(self):
  e=self.examples[0];original=json.loads((S/'learn/forcing-net/example-1.json').read_bytes())
  for mode in ['opening','forced-highlight','ready']:
   d=copy.deepcopy(original)
   if mode=='opening':d['presentation']['captions'][0]['start']+=1000
   elif mode=='ready':next(f for f in d['frames']if f['do']=='ready')['digit']=5
   else:
    f=next(f for f in d['frames']if f.get('count')==2);d['presentation']['focus'].append({'start':f['time']-100,'duration':1000,'shape':'rect','target':f['at'],'from':6,'to':2})
   with self.subTest(mode=mode),self.assertRaises(ValueError):v._net_stories.validate_story(d,e,number=1,**v.net_arguments())
 def test_earlier_signed_chain_proofs_require_all_original_starts(self):
  cs={i:set(range(1,10))for i in range(81)};cs.update({0:{1,2},1:{1,3},9:{2,3},10:{3,4,5}})
  for i in [2,10,11,18,19,20]:cs[i].discard(1)
  p={'kind':'original-multiple-chain','target':[10,3],'group':{'kind':'cell','cell':0},'starts':[[0,1],[0,2]],'paths':[[[0,1,True],[1,1,False],[1,3,True],[10,3,False]],[[0,2,True],[9,2,False],[9,3,True],[10,3,False]]]}
  self.assertEqual(v._net_chains.prove(p,cs,b=v._intermediate),(10,3));p['starts'].pop();p['paths'].pop()
  with self.assertRaises(ValueError):v._net_chains.prove(p,cs,b=v._intermediate)
if __name__=='__main__':unittest.main()
