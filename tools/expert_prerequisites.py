"""Earlier catalogue rules for expert-example suitability, never a solution oracle.

Pure candidate deductions and a deterministic fixed point.
Uniqueness deductions require the original root's separate one-solution check.
"""
from itertools import combinations,product
import time
from collections import defaultdict,deque
from pathlib import Path
import importlib.util,json,re

def _load(name):
 spec=importlib.util.spec_from_file_location('expert_prior_'+name,Path(__file__).with_name(name+'.py'));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
b=_load('intermediate_proofs')
ordinary=_load('lesson_suitability')
advanced=_load('advanced_proofs')
multicoloring=_load('multicoloring')
sue=_load('sue_de_coq')
xchain=_load('x_chain')
xychain=_load('xy_chain')
aic=_load('aic')
grouped=_load('grouped_aic')
als=_load('als_xz')

def emit(name,targets,cells=(),digits=(),unit=None,**details):
 return ordinary.witness(name,unit,cells,digits,targets,**details)

def fish(cs):
 seen=set()
 for transpose in [False,True]:
  base=lambda i:i%9 if transpose else i//9
  cross=lambda i:i//9 if transpose else i%9
  for d in range(1,10):
   live={r:{i for i in cs if base(i)==r and d in cs[i]}for r in range(9)}
   for size in [2,3,4]:
    for finbase in range(9):
     if len(live[finbase])<2:continue
     eligible=[r for r in range(9)if r!=finbase and 2<=len(live[r])<=size]
     for others in combinations(eligible,size-1):
      forced_covers={cross(i)for r in others for i in live[r]}
      if len(forced_covers)>size:continue
      for extra in combinations(sorted({cross(i)for i in live[finbase]}-forced_covers),size-len(forced_covers)):
       covers=forced_covers|set(extra);bases=sorted([finbase,*others]);positions=set().union(*(live[r]for r in bases));fins={i for i in positions if cross(i)not in covers};body=positions-fins
       if not fins or len({i//27*3+i%9//3 for i in fins})!=1 or {cross(i)for i in body}!=covers or any(not any(base(i)==r for i in body)for r in bases):continue
       key=(transpose,d,tuple(bases),tuple(sorted(covers)))
       if key in seen:continue
       seen.add(key);targets={(i,d)for i in cs if d in cs[i]and base(i)not in bases and cross(i)in covers and all(i in b.PEERS[f]for f in fins)}
       if not targets:continue
       regular=all(len({cross(i)for i in body if base(i)in subset})>n for n in range(1,size)for subset in combinations(bases,n))
       name=('finned-'if regular else'sashimi-')+{2:'x-wing',3:'swordfish',4:'jellyfish'}[size]
       yield emit(name,targets,positions,[d],orientation='columns'if transpose else'rows',baseUnits=bases,coverUnits=sorted(covers),fins=sorted(fins))

def components(cs,d):
 edges,units=advanced._conjugates(cs,d);graph=defaultdict(set)
 for i,j in edges:graph[i].add(j);graph[j].add(i)
 unseen=set(graph);result=[]
 while unseen:
  root=min(unseen);colors={root:0};queue=deque([root]);valid=True
  while queue:
   i=queue.popleft()
   for j in graph[i]:
    if j in colors:
     if colors[j]==colors[i]:valid=False
    else:colors[j]=1-colors[i];queue.append(j)
  cells=set(colors);unseen-=cells
  if not valid:raise ValueError('Earlier conjugate component is not bipartite')
  component_edges={e for e in edges if e[0]in cells};result.append({'cells':sorted(cells),'edges':[list(e)for e in sorted(component_edges)],'colors':[sorted(i for i in colors if colors[i]==c)for c in [0,1]],'units':[[('row','column','box')[n//9],n%9]for n,e in units if e in component_edges]})
 return result

def colors_and_turbot(cs):
 for d in range(1,10):
  parts=components(cs,d);edges,_=advanced._conjugates(cs,d)
  for left,right in combinations(sorted(edges),2):
   if len(set(left+right))!=4:continue
   for a,z in product([0,1],repeat=2):
    if right[z]in b.PEERS[left[a]]:
     ends=[left[1-a],right[1-z]];targets=b._common(cs,ends,d)
     if targets:yield emit('turbot-fish',targets,left+right,[d],strongLinks=[list(left),list(right)],bridge=[left[a],right[z]])
  for part in parts:
   for rule,bad in [('trap',None),('wrap',0),('wrap',1)]:
    p={'digit':d,'component':part['cells'],'edges':part['edges'],'colors':part['colors'],'units':part['units'],'rule':rule}
    if bad is not None:p['badColor']=bad
    try:targets,_,_=advanced._coloring(p,cs)
    except ValueError:continue
    if targets:yield emit('simple-coloring',targets,part['cells'],[d],pattern=p)
  for one,two in combinations(parts,2):
   for a,z in product([0,1],repeat=2):
    p={'digit':d,'components':[one,two],'rule':'type1','interaction':[a,z]}
    try:targets,_,_=multicoloring.derive(p,cs,base=b,advanced=advanced)
    except ValueError:continue
    yield emit('multi-coloring',targets,one['cells']+two['cells'],[d],pattern=p)
   for pair in [(one,two),(two,one)]:
    for a in [0,1]:
     p={'digit':d,'components':list(pair),'rule':'type2','interaction':[a]}
     try:targets,_,_=multicoloring.derive(p,cs,base=b,advanced=advanced)
     except ValueError:continue
     yield emit('multi-coloring',targets,one['cells']+two['cells'],[d],pattern=p)

def remote(cs):
 pairs=defaultdict(list)
 for i,ds in cs.items():
  if len(ds)==2:pairs[tuple(sorted(ds))].append(i)
 for digits,cells in pairs.items():
  graph={i:set(cells)&b.PEERS[i]for i in cells}
  for start in sorted(cells):
   previous={start:None};queue=deque([start])
   while queue:
    i=queue.popleft()
    for j in graph[i]:
     if j not in previous:previous[j]=i;queue.append(j)
   for end in sorted(previous):
    if end<=start or end in b.PEERS[start]:continue
    path=[];i=end
    while i is not None:path.append(i);i=previous[i]
    path.reverse()
    if len(path)<4 or len(path)%2:continue
    p={'cells':path,'digits':list(digits)}
    try:targets,_,_=advanced._remote_pairs(p,cs)
    except ValueError:continue
    if targets:yield emit('remote-pairs',targets,path,digits,pattern=p)

def rectangles(grid,cs):
 for rows in combinations(range(9),2):
  for cols in combinations(range(9),2):
   corners=[r*9+c for r in rows for c in cols]
   if not all(i in cs for i in corners)or len({i//27*3+i%9//3 for i in corners})!=2:continue
   pair=next((cs[i]for i in corners if len(cs[i])==2),None)
   if pair is None or not all(pair<=cs[i]for i in corners):continue
   roofs=[i for i in corners if pair<cs[i]];floors=set(corners)-set(roofs)
   if len(roofs)==1:yield emit('unique-rectangle',{(roofs[0],d)for d in pair},corners,pair)
   if len(roofs)in [2,3]:
    diagonal=len(roofs)==2 and roofs[0]//9!=roofs[1]//9 and roofs[0]%9!=roofs[1]%9
    extras=set().union(*(cs[i]-pair for i in roofs))
    if len(extras)==1 and all(cs[i]-pair==extras for i in roofs):
     z=next(iter(extras));targets=b._common(cs,roofs,z,excluded=corners)
     if targets:yield emit('unique-rectangle-type-5'if diagonal or len(roofs)==3 else'unique-rectangle-type-2',targets,corners,[*pair,z])
    if len(roofs)==2 and not diagonal:
     shared=[(u,unit)for u,unit in enumerate(b.UNITS)if set(roofs)<=unit]
     for u,unit in shared:
      for x in pair:
       if b._live(cs,unit,x)==set(roofs):yield emit('unique-rectangle-type-4',{(i,d)for i in roofs for d in pair-{x}},corners,pair,unit=u)
      if len(extras)==2:
       for partner in unit-set(corners):
        if cs.get(partner)==extras:
         scope=set().union(*(v for _,v in shared if partner in v))-set(corners)-{partner};targets={(i,d)for i in scope for d in cs.get(i,set())&extras}
         if targets:yield emit('unique-rectangle-type-3',targets,[*corners,partner],pair|extras,unit=u)
    if diagonal:
     for x in pair:
      if all(b._live(cs,b.UNITS[u],x)==set(corners)&b.UNITS[u]for u in [*rows,*[9+c for c in cols]]):yield emit('unique-rectangle-type-6',{(i,x)for i in roofs},corners,pair)
    for a in floors:
     d=next(i for i in corners if i//9!=a//9 and i%9!=a%9);r,c=divmod(d,9)
     for x in pair:
      if b._live(cs,b.UNITS[r],x)=={i for i in corners if i//9==r}and b._live(cs,b.UNITS[9+c],x)=={i for i in corners if i%9==c}:
       yield emit('hidden-rectangle',{(d,y)for y in pair-{x}},corners,pair)
 special=[i for i in cs if len(cs[i])==3]
 if len(special)==1 and all(len(v)==2 or i==special[0]for i,v in cs.items()):
  i=special[0]
  for x in cs[i]:
   reduced={j:(v-{x}if j==i else v)for j,v in cs.items()}
   if all(len(b._live(reduced,u,d))==2 for u in b.UNITS for d in b.DIGITS-{grid[j]for j in u}):
    targets={(i,d)for d in cs[i]-{x}}|{(j,x)for j in b.PEERS[i]if x in cs.get(j,())}
    yield emit('bug-plus-one',targets,cs,[x],placement=[i,x])

def deductions(grid,cs,*,unique=False,include_x=False,include_xy=False,include_aic=False,include_grouped=False,include_als=False,deadline=None):
 yield from ordinary.rectangle_simpler_deductions(grid,cs)
 yield from fish(cs)
 yield from colors_and_turbot(cs)
 yield from remote(cs)
 if unique:yield from rectangles(grid,cs)
 for p,targets,_,_ in sue.enumerate_patterns(cs,base=b):yield emit('sue-de-coq',targets,[*p['intersection'],p['lineCell'],p['boxCell']],p['digits'],pattern=p)
 if include_x:
  for item in xchain.earlier_deductions(cs,base=b,deadline=deadline):
   p=item['pattern'];yield emit('x-chain',item['targets'],p['nodes'],[p['digit']],pattern=p)

 if include_xy:
  for item in xychain.earlier_deductions(cs,base=b,deadline=deadline):
   p=item['pattern'];yield emit('xy-chain',item['targets'],p['cells'],p['values'],pattern=p)

 if include_aic:
  for item in aic.earlier_deductions(cs,base=b,deadline=deadline):yield emit('aic',item['targets'],[i for i,d in item['nodes']],[d for i,d in item['nodes']],nodes=item['nodes'])
 if include_grouped:
  for item in grouped.earlier_deductions(cs,base=b,aic=aic,deadline=deadline):yield emit('grouped-aic',item['targets'],[*item['groupCells'],*[i for i,d in item['path']]],[item['digit']],groupCells=item['groupCells'],path=item['path'])
 if include_als:
  for item in als.earlier_deductions(cs,base=b,deadline=deadline):
   p=item['pattern'];yield emit('als-xz',item['targets'],sorted(set(p['A']['cells'])|set(p['B']['cells'])),[p['x'],p['z']],pattern=p)

def audit(example,*,catalogue,unique_root,max_seconds=60,technique='sue-de-coq'):
 b._require(type(example)is dict and type(example.get('grid'))is str and re.fullmatch('[0-9]{81}',example['grid']),'Exact original grid required for earlier-rule audit');raw=example.get('targets');b._require(type(raw)is list and raw,'Nonempty original targets required');typed=[b._choice(q)for q in raw];b._require(len(typed)==len(set(typed)),'Distinct original targets required')
 deadline=time.monotonic()+max_seconds;text=example['grid'];unique_root(text);rank={x['slug']:i for i,x in enumerate(catalogue['techniques'])};grid=list(map(int,text));cs={i:set(v)for i,v in b._candidates(grid).items()};wanted=set(map(tuple,example['targets']));steps=[]
 b._require(technique in rank,'Unknown catalogue technique');b._require(all(d in cs.get(i,())for i,d in wanted),'Every target must initially be available')
 for _ in range(729):
  if time.monotonic()>deadline:raise TimeoutError('Earlier-rule audit deadline exhausted; no qualification')
  choices=[]
  for w in deductions(grid,cs,unique=True,include_x=rank[technique]>rank['x-chain'],include_xy=rank[technique]>rank['xy-chain'],include_aic=rank[technique]>rank['aic'],include_grouped=rank[technique]>rank['grouped-aic'],include_als=rank[technique]>rank['als-xz'],deadline=deadline):
   if time.monotonic()>deadline:raise TimeoutError('Earlier-rule audit deadline exhausted; no qualification')
   if rank[w['technique']]>=rank[technique]:continue
   hit=wanted&set(map(tuple,w['eliminations']))
   if hit:return {'state':'REJECT','witness':w,'matchingTargets':[list(q)for q in sorted(hit)],'precedingSteps':steps}
   choices.append(w)
  if time.monotonic()>deadline:raise TimeoutError('Earlier-rule audit deadline exhausted; no qualification')
  if not choices:return {'state':'PASS','scope':'Deterministic fixed point of earlier bounded catalogue profiles','steps':steps}
  choices.sort(key=lambda w:(rank[w['technique']],str(w['unit']),w['cells'],w['digits']))
  w=choices[0];steps.append(ordinary.observed_witness(grid,cs,w));ordinary.apply_deduction(grid,cs,w)
 raise ValueError('Earlier-technique fixed-point bound exhausted; no pass')


def require_suitable(example,unique_root):
 catalogue=json.loads((Path(__file__).resolve().parents[1]/'learn/curriculum.json').read_bytes());result=audit(example,catalogue=catalogue,unique_root=unique_root,technique=example['slug'])
 if result['state']!='PASS':raise ValueError('Earlier '+result['witness']['technique']+' excludes an advertised target')
 return result
