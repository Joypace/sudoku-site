"""One initial two-cell group, followed by genuine ordinary literal links."""
import re,json,time
from collections import deque

def prepare(grid,root_index,digit,group,path,*,base):
 b=base;g=list(map(int,grid));cs=b._candidates(g);b._consistent(g,cs);b._require(not b._forced(g,cs),'Zero-single root required');root_index=b._integer(root_index,27,'root unit');digit=b._integer(digit,10,'digit',1);places=sorted(b._live(cs,b.UNITS[root_index],digit));group=b._cells(group);b._require(len(places)==3 and len(group)==2 and set(group)<set(places),'Exactly three root places, two grouped');outside=next(i for i in places if i not in group);other=next((n for n,u in enumerate(b.UNITS)if n!=root_index and set(group)<=u and outside not in u),None);b._require(other is not None,'Group must share a distinct intersecting unit');nodes=[b._choice(q)for q in path];b._require(len(nodes)in(7,9)and len(nodes)==len(set(nodes))and nodes[0]==(outside,digit)and nodes[-1][1]==digit,'Exact single-to-single tail required');strong=[];weak=[];has_cell=False
 for k,(a,z)in enumerate(zip(nodes,nodes[1:])):
  i,d=a;j,v=z;b._require(d in cs.get(i,())and v in cs.get(j,()),'Every literal must be live')
  if k%2:
   if i==j:
    b._require(d!=v and cs[i]=={d,v},'Actual bivalue cell required');c={'kind':'cell','cell':i,'choices':[[i,q]for q in sorted(cs[i])]};has_cell=True
   else:
    b._require(d==v,'Strong unit keeps one digit');n=next((n for n,u in enumerate(b.UNITS)if b._live(cs,u,d)=={i,j}),None);b._require(n is not None,'Actual conjugate unit required');c={'kind':'unit-digit','unit':('row','column','box')[n//9],'unitIndex':n%9,'digit':d,'choices':[[q,d]for q in sorted([i,j])]}
   strong.append(c)
  else:
   if i==j:b._require(d!=v,'Weak cell digits differ');weak.append({'kind':'cell','cell':i})
   else:
    b._require(d==v and j in b.PEERS[i],'Weak unit notes must see each other');n=next(n for n,u in enumerate(b.UNITS)if{i,j}<=u);weak.append({'kind':'unit-digit','unit':('row','column','box')[n//9],'unitIndex':n%9,'digit':d})
 b._require(has_cell and len({d for i,d in nodes})>=3,'Mixed grouped chain required, not a relabelled fish');targets=b._common(cs,[*group,nodes[-1][0]],digit);b._require(targets,'Full common targets required');choices=[[i,digit]for i in places];branches=[nodes[::2]if i==outside else[(i,digit)]for i in places]
 for branch in branches:
  state=g.copy();current=b._candidates(state)
  for k,(i,d)in enumerate(branch):
   b._require(d in current.get(i,())and(not k or(i,d)in b._forced(state,current)),'Only actual forced singles after first guess');state[i]=d;current=b._candidates(state);b._consistent(state,current);reached=all(state[j]!=v and v not in current.get(j,())for j,v in targets);b._require(reached==(k==len(branch)-1),'Exact full-target stopping point required')
 b._require(all(d!=5 and not(i%9==0 and d in(1,4,7))and not(i%9==8 and d in(3,6,9))for i,d in[*(tuple(q)for q in choices),*targets]),'Gesture limits')
 root={'kind':'unit-digit','unit':('row','column','box')[root_index//9],'unitIndex':root_index%9,'digit':digit,'choices':choices};group_unit={'unit':('row','column','box')[other//9],'unitIndex':other%9};frames=b._cell_frames([*group,*[i for i,d in nodes]])|{b._frame(root['unit'],root['unitIndex']),b._frame(group_unit['unit'],group_unit['unitIndex'])}
 for c in strong:
  if c['kind']=='unit-digit':frames.add(b._frame(c['unit'],c['unitIndex']))
 labels=set(nodes)|{(i,digit)for i in group}
 return {'slug':'grouped-aic','grid':grid,'pattern':{'kind':'grouped-aic-type-1','rootConstraint':root,'groupCells':group,'groupUnit':group_unit,'path':[list(q)for q in nodes],'strongConstraints':strong,'weakConstraints':weak},'targets':[list(q)for q in sorted(targets)],'branches':[[list(q)for q in branch]for branch in branches],'branchCoverage':{'kind':'constraint-choice-set','constraint':root},'branchOutcomes':[{'kind':'valid'}for _ in branches],'frames':[list(q)for q in sorted(frames)],'labels':[[i//9,i%9,d]for i,d in sorted(labels)]}


def validate(e,*,base):
 b=base;b._require(type(e)is dict and e.get('slug')=='grouped-aic'and type(e.get('grid'))is str and re.fullmatch('[0-9]{81}',e['grid']),'Exact Grouped AIC namespace and grid required');p=e.get('pattern');b._require(type(p)is dict and set(p)=={'kind','rootConstraint','groupCells','groupUnit','path','strongConstraints','weakConstraints'}and p['kind']=='grouped-aic-type-1','Exact initial-group Type1 profile required');root=p['rootConstraint'];b._require(type(root)is dict and set(root)=={'kind','unit','unitIndex','digit','choices'}and root['kind']=='unit-digit'and root['unit']in['row','column','box'],'A full three-place root unit is required');n=b._integer(root['unitIndex'],9,'root index')+{'row':0,'column':9,'box':18}[root['unit']];canonical=prepare(e['grid'],n,root['digit'],p['groupCells'],p['path'],base=b);encode=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
 for key in ['pattern','targets','branches','branchCoverage','branchOutcomes','frames','labels']:b._require(encode(e.get(key))==encode(canonical[key]),'Exact derived Grouped AIC '+key+' required')

def validate_story(data,example,*,common,base,valid_copy):valid_copy.validate_story(data,example,common=common,base=base)

def earlier_deductions(cs,*,base,aic,deadline):
 """Mathematical initial-group profile; no UI/valid-copy filters in negative audits."""
 b=base;strong,weak=aic._graphs(cs,base=b);seen=set()
 for root_index,u in enumerate(b.UNITS):
  for digit in range(1,10):
   places=sorted(b._live(cs,u,digit))
   if len(places)!=3:continue
   for group in __import__('itertools').combinations(places,2):
    outside=next(i for i in places if i not in group)
    if not any(n!=root_index and set(group)<=v and outside not in v for n,v in enumerate(b.UNITS)):continue
    ends={q for q in strong if q[1]==digit and q[0]not in group and q!=(outside,digit)and b._common(cs,[*group,q[0]],digit)}
    if not ends:continue
    dist={(q,True):0 for q in ends};queue=deque(dist)
    while queue:
     q,truth=queue.popleft()
     for z in(strong[q]if truth else weak[q]):
      key=(z,not truth)
      if key not in dist:dist[key]=dist[(q,truth)]+1;queue.append(key)
    def walk(path):
     if time.monotonic()>deadline:raise TimeoutError('Earlier grouped enumeration deadline; no qualification')
     truth=len(path)%2==1
     if len(path)>1 and dist.get((path[-1],truth),100)>9-len(path):return
     if len(path)in(7,9)and path[-1]in ends:
      cell_link=any(path[k][0]==path[k+1][0]for k in range(1,len(path)-1,2))
      if cell_link and len({d for i,d in path})>=3:
       targets=b._common(cs,[*group,path[-1][0]],digit);key=(digit,tuple(sorted(targets)))
       if targets and key not in seen:seen.add(key);yield {'groupCells':list(group),'path':path,'targets':targets,'rootIndex':root_index,'digit':digit}
     if len(path)>=9:return
     edges=strong[path[-1]]if not truth else(weak[path[-1]]if path[-1]in weak else{q for q in strong if q!=path[-1]and(q[0]==path[-1][0]or q[1]==path[-1][1]and q[0]in b.PEERS[path[-1][0]])})
     for q in sorted(edges):
      if q not in path:yield from walk(path+[q])
    yield from walk([(outside,digit)])
