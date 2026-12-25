"""Idea-driven Multi Colors: signed touching-cell cases and contact warnings."""
from itertools import combinations

def snapshot(g,cs,b):
 forced=b._forced(g,cs);claims={};starving=[]
 for i,d in forced:
  r,c=divmod(i,9)
  for key in[(0,r,c),(1,r,d-1),(2,c,d-1),(3,r//3*3+c//3,d-1)]:claims.setdefault(key,[]).append([i,d])
 for i,ds in cs.items():
  if not ds:starving.append([0,i//9,i%9])
 for n,u in enumerate(b.UNITS):
  for d in range(1,10):
   if d not in{g[i]for i in u}and not b._live(cs,u,d):starving.append([1+n//9,n%9,d-1])
 crowded={k:sorted(v)for k,v in claims.items()if len(v)>1}
 return {'valid':not(starving or crowded),'singles':len(forced),'starvingConstraints':sorted(starving),'crowdedConstraints':[list(k)for k in sorted(crowded)],'crowdedClaims':[{'constraint':list(k),'choices':crowded[k]}for k in sorted(crowded)]}

def fill(g,cs,i,d,b):
 if d not in cs.get(i,()):raise ValueError('Unavailable chain fill')
 g=g.copy();g[i]=d;cs={j:set(ds)&cs[j]for j,ds in b._candidates(g).items()};return g,cs

def evidence(i,component,cs,d):
 for a,z in component['edges']:
  j=z if a==i else a if z==i else None
  if j is not None and j in cs and d not in cs[j]:return {'edge':[i,j]}
 raise ValueError('The forced move needs an actual named chain link')

def trace(grid,p,touch,kind,targets,*,b,initial_notes=None):
 d=p['digit'];a,z=touch;A,B=p['components'];ai=next(k for k,c in enumerate(A['colors'])if a in c);bi=next(k for k,c in enumerate(B['colors'])if z in c);g=list(map(int,grid));cs={i:set(ds)for i,ds in (initial_notes if initial_notes is not None else b._candidates(g)).items()};steps=[]
 if kind=='other':
  # "a is not d" means its chain partner is: put d there, rather than crossing out a note.
  j=min(x for e in A['edges']if a in e for x in e if x!=a);g,cs=fill(g,cs,j,d,b);assumption={'kind':'fill','choice':[j,d]};desired=[(i,0)for i in A['colors'][1-ai]if i!=j]
 else:g,cs=fill(g,cs,a,d,b);assumption={'kind':'fill','choice':[a,d]};desired=[(i,0)for i in A['colors'][ai]if i!=a]+[(i,1)for i in B['colors'][1-bi]]
 for _ in range(81):
  state=snapshot(g,cs,b)
  if not state['valid']:
   if p['rule']!='type2' or kind!='is':raise ValueError('Unexplained or premature warning')
   witnesses=[];bunits={tuple(u)for u in B['units']};names=['row','column','box']
   for key in state['starvingConstraints']:
    if key[0]==0 or key[2]!=d-1 or (names[key[0]-1],key[1])not in bunits:raise ValueError('Starvation is not in the second chain')
    witnesses.append({'kind':'B-chain-no-place','constraint':key})
   for c in state['crowdedClaims']:
    key=c['constraint'];qs=c['choices']
    if key[0]==0 or key[2]!=d-1 or len(qs)!=2 or any(v!=d for i,v in qs):raise ValueError('Warning is not a named-chain single-digit conflict')
    x,y=qs[0][0],qs[1][0]
    if x in B['cells']and y in B['cells']and any(x in B['colors'][k]and y in B['colors'][1-k]for k in range(2))and (names[key[0]-1],key[1])in bunits:
     witnesses.append({'kind':'B-both-halves-conflict','constraint':key,'choices':qs,'forcingLinks':[evidence(x,B,cs,d),evidence(y,B,cs,d)]});continue
    if x not in A['colors'][ai]:x,y=y,x
    if x not in A['colors'][ai]or y not in B['colors'][1-bi]:raise ValueError('Warning is unrelated to the two approved chains')
    witnesses.append({'kind':'second-touch-conflict','constraint':key,'AChoice':[x,d],'BChoice':[y,d],'AForcingLink':evidence(x,A,cs,d),'BForcingLink':evidence(y,B,cs,d)})
   if not witnesses:raise ValueError('No actual both-halves/contact warning')
   return {'assumption':assumption,'fills':([[a,d]]if kind=='is'else[])+[q['choice']for q in steps],'links':steps,'outcome':{'kind':'touching-chain-contradiction','state':state,'witnesses':witnesses},'remainingChoices':{str(i):sorted(cs[i])for i in sorted(cs)}}
  desired=[(i,k)for i,k in desired if g[i]==0]
  if not desired:
   if p['rule']=='type2':raise ValueError('Both-halves rule did not reach its intended warning')
   if not all(g[i]!=v and v not in cs.get(i,())for i,v in targets):raise ValueError('Not every target was excluded')
   return {'assumption':assumption,'fills':[assumption['choice']]+[q['choice']for q in steps],'links':steps,'outcome':{'kind':'valid','state':state},'remainingChoices':{str(i):sorted(cs[i])for i in sorted(cs)}}
  forced=b._forced(g,cs);choices=[(i,k)for i,k in desired if(i,d)in forced]
  if not choices:raise ValueError('Chain implication needs a non-forced or unrelated move')
  # Follow A first, as approved, then the reached B links; every move needs its own
  # initial two-place link, rather than a generic single elsewhere on the grid.
  i,k=min(choices,key=lambda q:(q[1]!=0,q[0]));link=evidence(i,[A,B][k],cs,d);steps.append({'choice':[i,d],'chain':['A','B'][k],**link});g,cs=fill(g,cs,i,d,b)
 raise ValueError('Chain walk did not finish')

def prepare(grid,p,*,b,math,advanced,initial_notes=None):
 g=list(map(int,grid));cs={i:set(ds)for i,ds in (initial_notes if initial_notes is not None else b._candidates(g)).items()};b._consistent(g,cs);b._require(not b._forced(g,cs),'Initial dilemma required');targets,frames,labels=math.derive(p,cs,base=b,advanced=advanced);d=p['digit'];ok=lambda i:d!=5 and not(i%9==0 and d in(1,4,7))and not(i%9==8 and d in(3,6,9));b._require(all(ok(i)for i,z in targets),'Unsupported root note strike');A,B=p['components'];b._require(len(A['cells'])>=3 and len(B['cells'])>=3,'Use two visibly substantial complete chains');touches=[(i,j)for i in A['cells']for j in B['cells']if j in b.PEERS[i]];records=[]
 if p['rule']=='type1':
  ai,bi=p['interaction'];touches=[(i,j)for i,j in touches if i in A['colors'][ai]and j in B['colors'][bi]]
 else:
  ai=p['interaction'][0];touches=[(i,j)for i,j in touches if i in A['colors'][ai]]
 for a,z in sorted(touches):
  if not ok(a):continue
  try:
   copies=[trace(grid,p,(a,z),'is',targets,b=b,initial_notes=cs)]
   if p['rule']=='type1':copies.append(trace(grid,p,(a,z),'other',targets,b=b,initial_notes=cs))
  except ValueError:continue
  records.append({'touch':[a,z],'copies':copies})
 if not records:raise ValueError('No faithful visible signed-case/contact proof with the current App warning model')
 result=records[0];return {'slug':'multi-coloring','grid':grid,'pattern':p,'targets':[list(q)for q in sorted(targets)],'touch':result['touch'],'ideaCopies':result['copies'],'frames':[list(q)for q in sorted(frames)],'labels':[list(q)for q in sorted(labels)]}


def validate_preparation(e, *, b, prior):
 """Replay named, earlier deductions; a lesson never invents starting notes."""
 grid=list(map(int,e['grid']));cs={i:set(ds)for i,ds in b._candidates(grid).items()}
 b._require(not b._forced(grid,cs),'Initial puzzle must have no singles')
 steps=e.get('preparation',[])
 b._require(type(steps)is list and len(steps)<=32,'Bounded preparation required')
 for declared in steps:
  b._require(type(declared)is dict and declared.get('technique')in ('pointing','claiming','naked-pair','hidden-pair'), 'Only explained elementary note preparation is allowed')
  b._require('placement'not in declared,'Preparation cannot hide a fill')
  actual=list(prior.deductions(grid,cs,unique=True,include_x=False,include_xy=False,include_aic=False,include_grouped=False))
  b._require(declared in actual,'Starting-note deletion is not a current proved deduction')
  prior.ordinary.apply_deduction(grid,cs,declared)
 b._require(not b._forced(grid,cs),'Main chain demonstration must start with no singles')
 return cs


def validate(e, *, base, advanced, math, prior):
 """Two genuine chains and the signed touching-cell / both-halves argument."""
 b=base
 b._require(type(e)is dict and e.get('slug')=='multi-coloring' and type(e.get('ideaVersion'))is int and e['ideaVersion']==1,'Multi-coloring idea profile required')
 b._require(type(e.get('grid'))is str and len(e['grid'])==81 and all(q in '0123456789'for q in e['grid']),'Exact starting givens required')
 notes=validate_preparation(e,b=b,prior=prior)
 expected=prepare(e['grid'],e['pattern'],b=b,math=math,advanced=advanced,initial_notes=notes)
 # JSON comparison preserves numeric types (True and 1 must not alias).
 import json
 for key in ('targets','touch','ideaCopies','frames','labels'):
  b._require(json.dumps(e.get(key),sort_keys=True,separators=(',',':'))==json.dumps(expected[key],sort_keys=True,separators=(',',':')),'Idea demonstration does not match the actual chains: '+key)
 return expected
