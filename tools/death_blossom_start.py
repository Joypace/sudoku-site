"""Prove pre-start deductions, including complete two- and three-ALS rules."""
from itertools import combinations
from pathlib import Path
import json,time

canonical=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)

def group(q,cs,*,base,quality):
 b=base;b._require(type(q)is dict and set(q)=={'unit','unitIndex','cells','digits'},'Exact earlier ALS group required');cells=b._cells(q['cells']);ds=b._digits(q['digits'],len(cells)+1)
 b._require(cells==sorted(cells)and 1<=len(cells)<=8 and set(cells)<=b._unit(q)and all(i in cs for i in cells),'Live earlier ALS cells in their unit required')
 b._require(ds==set().union(*(cs[i]for i in cells))and quality.matching(cells,cs),'Earlier group must have one extra number and a legal assignment');return set(cells),ds

def complete_proof(w,cs,*,base,quality):
 """Derive the declared removal from group cardinalities and every linking place."""
 b=base;b._require(type(w)is dict,'Complete earlier ALS proof required');i,d=b._choice(w['target']);b._require(d in cs.get(i,()),'Earlier target must still be present')
 if w.get('technique')=='als-xz':
  groups=[]
  for key in ['A','B']:
   q=w[key];b._require(type(q)is dict and set(q)=={'cells','digits','unit'}and type(q['unit'])is int and 0<=q['unit']<27,'Exact earlier two-group unit required');groups.append({'cells':q['cells'],'digits':q['digits'],'unit':('row','column','box')[q['unit']//9],'unitIndex':q['unit']%9})
 else:
  b._require(w.get('technique')=='als-xy-wing'and w.get('rule')=='three-ALS'and set(w)=={'technique','rule','target','groups','links'}and len(w['groups'])==3,'Exact general three-group proof required');groups=w['groups']
 checked=[group(q,cs,base=b,quality=quality)for q in groups]
 places=lambda k,x:{j for j in checked[k][0]if x in cs[j]}
 def linked(a,c,x):return x in checked[a][1]&checked[c][1]and all(k in b.PEERS[j]for j in places(a,x)for k in places(c,x))
 inside=set().union(*(q[0]for q in checked))
 if len(groups)==3:
  b._require(i not in inside,'Earlier three-group target must be outside the groups');x,y=w['links'];b._require(type(x)is int and type(y)is int and x!=y and d not in(x,y)and linked(0,1,x)and linked(1,2,y),'Both different three-group restricted links required');b._require(d in checked[0][1]&checked[2][1]and all(i in b.PEERS[j]for j in places(0,d)|places(2,d)),'Three-group endpoint number must see the target');return
 x=w['x'];b._require(type(x)is int and linked(0,1,x),'Two-group restricted link required')
 if w.get('rule')=='common-digit':
  b._require(i not in inside and set(w)=={'technique','rule','target','x','A','B'}and d!=x and d in checked[0][1]&checked[1][1]and all(i in b.PEERS[j]for j in places(0,d)|places(1,d)),'Two-group common-digit removal required')
 else:
  b._require(w.get('rule')=='double-locked-group'and set(w)=={'technique','rule','target','restrictedCommon','lockedGroup','x','A','B'},'Exact double-linked earlier rule required');r=w['restrictedCommon'];b._require(type(r)is list and len(r)==2 and len(set(r))==2 and x==r[0]and all(type(t)is int and linked(0,1,t)for t in r),'Two distinct restricted links required');key=w['lockedGroup'];b._require(key in ['A','B'],'Name the locked group');k=['A','B'].index(key);b._require(i not in checked[k][0]and d in checked[k][1]-set(r)and all(i in b.PEERS[j]for j in places(k,d)),'Double-linked group must contain the removed number')

def shorter_three(cs,*,base,quality,deadline):
 groups=quality.all_groups(cs,base);adj=[[]for g in groups]
 for a,c in combinations(range(len(groups)),2):
  if time.monotonic()>deadline:raise TimeoutError('Earlier three-group audit deadline; no qualification')
  A,B=groups[a],groups[c]
  for x in sorted(A['digits']&B['digits']):
   if not(B['places'][x]&~A['common'][x]):adj[a].append((c,x));adj[c].append((a,x))
 wanted={d:sum(1<<i for i in cs if d in cs[i])for d in base.DIGITS}
 describe=lambda q:{'cells':q['cells'],'digits':sorted(q['digits']),'unit':('row','column','box')[q['unit']//9],'unitIndex':q['unit']%9}
 for m,edges in enumerate(adj):
  for (a,x),(c,y)in combinations(edges,2):
   if time.monotonic()>deadline:raise TimeoutError('Earlier three-group audit deadline; no qualification')
   if a==c or x==y:continue
   A,M,B=groups[a],groups[m],groups[c]
   for z in sorted(A['digits']&B['digits']-{x,y}):
    hit=wanted[z]&A['common'][z]&B['common'][z]&~(A['cellMask']|M['cellMask']|B['cellMask'])
    if hit:return {'technique':'als-xy-wing','rule':'three-ALS','target':[(hit&-hit).bit_length()-1,z],'groups':[describe(g)for g in [A,M,B]],'links':[x,y]}
 return None

def position(e,*,base,quality,prior,four):
 b=base;g=list(map(int,e['grid']));cs={i:set(ds)for i,ds in b._candidates(g).items()};raw=e.get('startingCleanup');b._require(type(raw)is list and len(raw)<=32,'Bounded proved pre-start notes required');deadline=time.monotonic()+60
 def ordinary():return prior.deductions(g,cs,unique=True,include_x=True,include_xy=True,include_aic=True,include_grouped=True,include_als=True,deadline=deadline)
 for step in raw:
  b._require(type(step)is dict and 'placement'not in step,'No hidden pre-start fill');b._consistent(g,cs)
  if 'completeALSProof'in step:
   b._require(set(step)=={'technique','completeALSProof','eliminations'}and step['technique']==('als-chain'if step['completeALSProof'].get('kind')=='general-four-als-chain'else step['completeALSProof']['technique'])and step['eliminations']==[step['completeALSProof']['target']],'Earlier proof must bind its exact removal');
   if step['technique']=='als-chain':four.prove(step['completeALSProof'],cs,base=b,quality=quality,group_check=group)
   else:complete_proof(step['completeALSProof'],cs,base=b,quality=quality)
   i,d=step['eliminations'][0];cs[i].remove(d)
  else:
   found=next((w for w in ordinary()if canonical(prior.ordinary.observed_witness(g,cs,w))==canonical(step)),None);b._require(found is not None,'Each earlier note removal needs the exact earlier-rule proof');prior.ordinary.apply_deduction(g,cs,found)
 b._consistent(g,cs);b._require(not b._forced(g,cs),'The chain example must begin at Dilemma');b._require(next(ordinary(),None)is None,'Finish earlier published note deductions before the chain')
 b._require(quality.earlier_als_xz(cs,[(i,d)for i in sorted(cs)for d in sorted(cs[i])],base=b)is None,'Finish complete singly/doubly linked two-group deductions')
 b._require(shorter_three(cs,base=b,quality=quality,deadline=deadline)is None,'Finish general three-group deductions before Death Blossom');b._require(four.earlier(cs,base=b,quality=quality,deadline=deadline)is None,'Finish general four-group ALS chains before Death Blossom');return g,cs
