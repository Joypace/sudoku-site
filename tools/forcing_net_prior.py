"""Complete finite original-link forcing proofs, without UI or length filtering."""
from collections import deque,defaultdict
import time,json

def graph(cs,b):
 notes=[(i,d)for i in sorted(cs)for d in sorted(cs[i])];adj=defaultdict(list)
 for i,d in notes:
  for j,x in notes:
   if(i,d)==(j,x):continue
   if i==j or d==x and j in b.PEERS[i]:adj[(i,d,True)].append(((j,x,False),'weak'))
 def pair(a,c):adj[(*a,False)].append(((*c,True),'strong'));adj[(*c,False)].append(((*a,True),'strong'))
 for i,ds in cs.items():
  if len(ds)==2:a,c=sorted(ds);pair((i,a),(i,c))
 for u in b.UNITS:
  for d in range(1,10):
   homes=sorted(i for i in u if d in cs.get(i,()))
   if len(homes)==2:pair((homes[0],d),(homes[1],d))
 return adj

def reached(start,adj,deadline):
 first=(*start,True);parents={first:None};queue=deque([first])
 while queue:
  if time.monotonic()>deadline:raise TimeoutError('Earlier complete forcing-chain deadline')
  node=queue.popleft()
  for other,kind in adj[node]:
   if other not in parents:parents[other]=(node,kind);queue.append(other)
 return parents

def path(parents,end):
 result=[list(end)]
 while parents[end]is not None:end,kind=parents[end];result.append(list(end))
 return list(reversed(result))

def earlier(cs,*,b,deadline):
 adj=graph(cs,b);cache={};notes=[(i,d)for i in sorted(cs)for d in sorted(cs[i])]
 for start in notes:
  found=reached(start,adj,deadline);cache[start]=found
  bad=[(i,d)for i,d in notes if(i,d,True)in found and(i,d,False)in found]
  if bad:
   end=min(bad,key=lambda q:len(path(found,(*q,True)))+len(path(found,(*q,False))));return {'kind':'original-chain-contradiction','target':list(start),'paths':[path(found,(*end,True)),path(found,(*end,False))]}
 groups=[{'kind':'cell','cell':i}for i in sorted(cs)if len(cs[i])>=2]
 groups.extend({'kind':'unit','unit':n,'digit':d}for n,u in enumerate(b.UNITS)for d in range(1,10)if sum(d in cs.get(i,())for i in u)>=2);seen=set()
 for group in groups:
  starts=[(group['cell'],d)for d in sorted(cs[group['cell']])]if group['kind']=='cell'else[(i,group['digit'])for i in sorted(b.UNITS[group['unit']])if group['digit']in cs.get(i,())];key=tuple(starts)
  if key in seen:continue
  seen.add(key);shared=set.intersection(*[{(i,d)for i,d,yes in cache[start]if not yes}for start in starts]);shared&=set(notes)
  if shared:
   target=min(shared);return {'kind':'original-multiple-chain','target':list(target),'group':group,'starts':[list(q)for q in starts],'paths':[path(cache[q],(*target,False))for q in starts]}
 return None

def prove(w,cs,*,b):
 b._require(type(w)is dict and w.get('kind')in ['original-chain-contradiction','original-multiple-chain'],'An original-link forcing proof');target=b._choice(w['target']);b._require(target[1]in cs.get(target[0],()),'Earlier forcing target is live');adj=graph(cs,b);paths=w['paths'];b._require(type(paths)is list and paths,'Explicit original paths')
 for p in paths:
  b._require(type(p)is list and p and all(type(q)is list and len(q)==3 and type(q[0])is int and type(q[1])is int and type(q[2])is bool and q[1]in cs.get(q[0],())for q in p),'Live signed chain notes')
  for a,c in zip(p,p[1:]):b._require(any(other==tuple(c)for other,kind in adj[tuple(a)]),'Every strong/weak link comes from the original two-place state')
 if w['kind']=='original-chain-contradiction':b._require(set(w)=={'kind','target','paths'}and len(paths)==2 and all(p[0]==[*target,True]for p in paths)and paths[0][-1][:2]==paths[1][-1][:2]and{paths[0][-1][2],paths[1][-1][2]}=={False,True},'One assumption derives both truths of a single note')
 else:
  b._require(set(w)=={'kind','target','group','starts','paths'},'Exact multiple-chain proof');g=w['group']
  if g.get('kind')=='cell':b._require(set(g)=={'kind','cell'}and type(g['cell'])is int and 0<=g['cell']<81 and g['cell']in cs,'Real central cell');starts=[[g['cell'],d]for d in sorted(cs[g['cell']])]
  else:b._require(g.get('kind')=='unit'and set(g)=={'kind','unit','digit'}and type(g['unit'])is int and 0<=g['unit']<27 and type(g['digit'])is int and 1<=g['digit']<=9,'Real unit-digit choice');starts=[[i,g['digit']]for i in sorted(b.UNITS[g['unit']])if g['digit']in cs.get(i,())]
  b._require(len(starts)>=2 and w['starts']==starts and len(paths)==len(starts)and all(p[0]==[*start,True]and p[-1]==[*target,False]for p,start in zip(paths,starts)),'Every possible original start must rule out that note')
 return target
