"""Synthetic geometry/contract tests; no discovered puzzle or native claims."""
from collections import Counter
import copy
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

TOOLS=Path(__file__).resolve().parents[1]/'tools'
def load(name):
 spec=importlib.util.spec_from_file_location('ur2_test_'+name,TOOLS/(name+'.py'))
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
proof=load('unique_rectangle_type2')
b=load('intermediate_proofs');rectangle=load('unique_rectangle');common=load('intermediate_stories')


def fixture(transpose=False):
 t=(lambda i:i%9*9+i//9) if transpose else (lambda i:i)
 corners=sorted(t(i) for i in [0,1,27,28]);roofs=sorted(t(i) for i in [0,1]);floors=sorted(set(corners)-set(roofs))
 cs={i:set(range(1,10)) for i in range(81)}
 for i in floors:cs[i]={1,2}
 for i in roofs:cs[i]={1,2,3}
 p={'type':2,'rows':sorted({i//9 for i in corners}),'columns':sorted({i%9 for i in corners}),
    'boxes':sorted({i//27*3+i%9//3 for i in corners}),'corners':corners,
    'roofs':roofs,'floors':floors,'digits':[1,2],'extra':3}
 targets,frames,labels=proof.derive(p,cs,base=b,rectangle=rectangle)
 e={'slug':'unique-rectangle-type-2','grid':'0'*81,'pattern':p,'proofMode':'uniqueness-disjunction',
    'coverage':{'kind':'roof-extra-disjunction','choices':[[i,3] for i in roofs]},
    'branches':[[[i,3]] for i in roofs],'branchOutcomes':[{'kind':'valid'},{'kind':'valid'}],
    'targets':[list(q) for q in sorted(targets)],'frames':[list(q) for q in sorted(frames)],
    'labels':[list(q) for q in sorted(labels)],'uniquenessPremise':{'kind':'unique-root','solutionCount':1}}
 return e,cs


def story(e):
 frames=[];time=0
 def add(do,**kw):
  nonlocal time
  time+=100;frames.append({'do':do,'time':time,**kw})
 cell=lambda i:{'part':'cell','cell':[i//9,i%9]}
 slot=lambda n:{'part':'slot','slot':n}
 for k,branch in enumerate(e['branches']):
  if k:add('tap',at=slot(1))
  add('tap',at=slot(k+2));i,d=branch[0];r,c=divmod(d-1,3)
  add('down',at=cell(i));add('move',at={**cell(i),'offset':[1.2*(c-1),1.2*(r-1)]})
  add('ready',digit=d);add('up')
 add('tap',at=slot(1))
 for n in (2,3):add('down',at=slot(n));add('move',at=slot(1));add('up')
 for i,d in e['targets']:
  r,c=divmod(d-1,3);dx,dy=c-1,r-1;scale=1.617/(2**.5 if dx and dy else 1)
  add('down',at=cell(i),inputDelay=440);add('move',at={**cell(i),'offset':[scale*dx,scale*dy]});add('up')
 checks={'initialStatus':'dilemma','boards':3,'validSlots':[0,1,2],
         'slotFills':[[n,i//9,i%9,d] for n,branch in enumerate(e['branches'],1) for i,d in branch],
         'overlays':[[1,0],[2,0]],'fills':[[i//9,i%9,0] for i in e['pattern']['roofs']],
         'notes':[[i//9,i%9,d,False] for i,d in e['targets']]+[[i//9,i%9,3,True] for i in e['pattern']['roofs']],
         'revealFrameCount':4,'revealLabelCount':10}
 return {'grid':e['grid'],'style':'chill','setup':[],'frames':frames,'expected':checks,
         'presentation':{'duration':time+500,'choiceReveal':{'start':500,'frames':e['frames'],'labels':e['labels']},
                         'coverage':e['coverage'],'uniquenessPremise':e['uniquenessPremise']}}

class Type2(unittest.TestCase):
 def test_both_roof_orientations_full_targets_and_structural_swap(self):
  for transposed in (False,True):
   e,cs=fixture(transposed);targets,frames,labels=proof.derive(e['pattern'],cs,base=b,rectangle=rectangle)
   self.assertTrue(targets);self.assertEqual(len(frames),4);self.assertEqual(len(labels),10)
   proof.conditional_swap(e['pattern'],[0]*81,rectangle=rectangle)
   p=e['pattern'];a=[0]*81;c=[0]*81
   for row,r in enumerate(p['rows']):
    for col,k in enumerate(p['columns']):a[r*9+k]=p['digits'][(row+col)%2];c[r*9+k]=p['digits'][(row+col+1)%2]
   self.assertNotEqual(a,c)
   for unit in b.UNITS:self.assertEqual(Counter(a[i] for i in unit),Counter(c[i] for i in unit))
   # Directly enumerate the forbidden no-Z rectangle completions only;
   # these partial assignments are not full solutions of an original root.
   self.assertEqual([a[i] for i in p['corners']],[1,2,2,1])

 def test_geometry_blanks_exact_candidates_and_typed_metadata(self):
  e,cs=fixture();p=e['pattern']
  for key,val in [('type',True),('roofs',[0,28]),('roofs',[0,0]),('floors',[27,True]),
                  ('boxes',[0,1]),('corners',[0,1,27,True]),('extra',1),('digits',[1,True])]:
   q=copy.deepcopy(p);q[key]=val
   with self.subTest(key=key),self.assertRaises(ValueError):proof.derive(q,cs,base=b,rectangle=rectangle)
  for i,value in [(0,None),(0,{1,2}),(0,{1,2,3,4}),(27,{1,2,3})]:
   mask=copy.deepcopy(cs)
   if value is None:del mask[i]
   else:mask[i]=value
   with self.subTest(i=i,value=value),self.assertRaises(ValueError):proof.derive(p,mask,base=b,rectangle=rectangle)







if __name__=='__main__':unittest.main()
