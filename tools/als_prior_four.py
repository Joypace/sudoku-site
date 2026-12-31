"""Complete bounded-time four-ALS prerequisite scan; a timeout never means pass."""
from itertools import combinations
import time

def earlier(cs,*,base,quality,deadline):
 groups=quality.all_groups(cs,base);adj=[[]for g in groups]
 for a,c in combinations(range(len(groups)),2):
  if time.monotonic()>deadline:raise TimeoutError('Complete four-group adjacency deadline')
  A,B=groups[a],groups[c]
  for d in sorted(A['digits']&B['digits']):
   if not(B['places'][d]&~A['common'][d]):adj[a].append((c,d));adj[c].append((a,d))
 wanted={z:sum(1<<i for i in cs if z in cs[i])for z in base.DIGITS};count=0
 describe=lambda g:{'cells':g['cells'],'digits':sorted(g['digits']),'unit':('row','column','box')[g['unit']//9],'unitIndex':g['unit']%9}
 for a,A in enumerate(groups):
  for b,x in adj[a]:
   for c,y in adj[b]:
    if c==a or y==x:continue
    for d,w in adj[c]:
     count+=1
     if count%256==0 and time.monotonic()>deadline:raise TimeoutError('Complete four-group inference deadline')
     if d in(a,b)or w==y:continue
     D=groups[d];inside=A['cellMask']|groups[b]['cellMask']|groups[c]['cellMask']|D['cellMask']
     for z in sorted(A['digits']&D['digits']-{x,w}):
      hit=wanted[z]&A['common'][z]&D['common'][z]&~inside
      if hit:return {'kind':'general-four-als-chain','groups':[describe(groups[k])for k in [a,b,c,d]],'links':[x,y,w],'z':z,'target':[(hit&-hit).bit_length()-1,z]}
 if time.monotonic()>deadline:raise TimeoutError('Complete four-group final deadline')
 return None

def prove(w,cs,*,base,quality,group_check):
 b=base;b._require(type(w)is dict and set(w)=={'kind','groups','links','z','target'}and w['kind']=='general-four-als-chain'and len(w['groups'])==4 and len(w['links'])==3,'Exact complete earlier four-group proof');groups=[group_check(q,cs,base=b,quality=quality)for q in w['groups']];z=b._integer(w['z'],10,'end number',1);i,d=b._choice(w['target']);b._require(z==d and z in cs.get(i,())and i not in set().union(*(g[0]for g in groups)),'Actual outside four-group target required');links=w['links'];places=lambda k,x:{j for j in groups[k][0]if x in cs[j]}
 for k,x in enumerate(links):b._require(type(x)is int and x in groups[k][1]&groups[k+1][1]and(not k or x!=links[k-1])and all(v in b.PEERS[u]for u in places(k,x)for v in places(k+1,x)),'All distinct adjacent restricted links required')
 b._require(z not in(links[0],links[-1])and z in groups[0][1]&groups[-1][1]and all(i in b.PEERS[j]for j in places(0,z)|places(3,z)),'Both chain ends must exclude the target')
