"""Mixed cell/unit AIC Type1 with complete first-link choices and actual singles."""
import re,json,time
def prepare(old,*,base):
 b=base;g=list(map(int,old['grid']));cs=b._candidates(g);b._consistent(g,cs);b._require(not b._forced(g,cs),'Zero-single root required');nodes=[b._choice(q)for q in old['pattern']['nodes']];b._require(len(nodes)in(8,10,12)and len(set(nodes))==len(nodes),'Four-to-six actual strong pairs required');b._require(nodes[0][1]==nodes[-1][1]and nodes[0][0]!=nodes[-1][0],'Type1 same-digit ends required');strong=[];weak=[];cell_links=[]
 for k,(a,z)in enumerate(zip(nodes,nodes[1:])):
  i,d=a;j,v=z;b._require(d in cs.get(i,())and v in cs.get(j,()),'Every literal must be live')
  if k%2==0:
   if i==j:
    b._require(cs[i]=={d,v}and d!=v,'Actual bivalue cell required');c={'kind':'cell','cell':i,'choices':[[i,q]for q in sorted(cs[i])]};cell_links.append(True)
   else:
    b._require(d==v,'Strong unit must use one digit');n=next((n for n,u in enumerate(b.UNITS)if b._live(cs,u,d)=={i,j}),None);b._require(n is not None,'Actual conjugate unit required');c={'kind':'unit-digit','unit':('row','column','box')[n//9],'unitIndex':n%9,'digit':d,'choices':[[q,d]for q in sorted([i,j])]};cell_links.append(False)
   strong.append(c)
  else:
   if i==j:b._require(d!=v,'Weak cell digits differ');weak.append({'kind':'cell','cell':i})
   else:
    b._require(d==v and j in b.PEERS[i],'Weak unit digits must see each other');n=next(n for n,u in enumerate(b.UNITS)if{i,j}<=u);weak.append({'kind':'unit-digit','unit':('row','column','box')[n//9],'unitIndex':n%9,'digit':d})
 b._require(any(cell_links)and not all(cell_links)and len({d for i,d in nodes})>=3,'Mixed cell/unit chain required, not X/XY relabel');targets=b._common(cs,[nodes[0][0],nodes[-1][0]],nodes[0][1]);b._require(targets,'Nonempty full targets required');choices=strong[0]['choices'];paths={nodes[0]:[nodes[0]],nodes[1]:nodes[1::2]};branches=[paths[tuple(q)]for q in choices]
 for branch in branches:
  state=g.copy();current=b._candidates(state)
  for k,(i,d)in enumerate(branch):
   b._require(d in current.get(i,())and(not k or(i,d)in b._forced(state,current)),'Later fills must be actual singles');state[i]=d;current=b._candidates(state);b._consistent(state,current);reached=all(state[j]!=v and v not in current.get(j,())for j,v in targets);b._require(reached==(k==len(branch)-1),'Exact stopping point required')
 limits=[tuple(q)for q in choices]+list(targets);b._require(all(d!=5 and not(i%9==0 and d in(1,4,7))and not(i%9==8 and d in(3,6,9))for i,d in limits),'Gesture limits')
 frames=b._cell_frames([i for i,d in nodes])
 for c in strong:
  if c['kind']=='unit-digit':frames.add(b._frame(c['unit'],c['unitIndex']))
 return {'slug':'aic','grid':old['grid'],'pattern':{'kind':'aic-type-1','nodes':[list(q)for q in nodes],'strongConstraints':strong,'weakConstraints':weak},'targets':[list(q)for q in sorted(targets)],'branches':[[list(q)for q in branch]for branch in branches],'branchCoverage':{'kind':'constraint-choice-set','constraint':strong[0]},'branchOutcomes':[{'kind':'valid'}for _ in branches],'frames':[list(q)for q in sorted(frames)],'labels':[[i//9,i%9,d]for i,d in sorted(set(nodes))]}


def validate(e,*,base):
 b=base;b._require(type(e)is dict and e.get('slug')=='aic'and type(e.get('grid'))is str and re.fullmatch('[0-9]{81}',e['grid']),'Exact AIC namespace and grid required');p=e.get('pattern');b._require(type(p)is dict and set(p)=={'kind','nodes','strongConstraints','weakConstraints'}and p['kind']=='aic-type-1'and type(p['nodes'])is list,'Exact Type1 literal-chain certificate required')
 canonical=prepare({'grid':e['grid'],'pattern':{'nodes':p['nodes']}},base=b)
 encode=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
 for key in ['pattern','targets','branches','branchCoverage','branchOutcomes','frames','labels']:b._require(encode(e.get(key))==encode(canonical[key]),'Exact derived AIC '+key+' required')

def validate_story(data,example,*,common,base,valid_copy):
 valid_copy.validate_story(data,example,common=common,base=base)

def _graphs(cs,*,base):
 b=base;strong={}
 def add(a,z):strong.setdefault(a,set()).add(z);strong.setdefault(z,set()).add(a)
 for i,ds in cs.items():
  if len(ds)==2:a,z=sorted(ds);add((i,a),(i,z))
 for u in b.UNITS:
  for d in range(1,10):
   places=sorted(b._live(cs,u,d))
   if len(places)==2:add((places[0],d),(places[1],d))
 def sees(a,z):return a!=z and(a[0]==z[0]or a[1]==z[1]and z[0]in b.PEERS[a[0]])
 weak={a:{z for z in strong if sees(a,z)}for a in strong}
 return strong,weak


def earlier_deductions(cs,*,base,deadline):
 """Bounded mixed4..6pair literal chains; UI restrictions never filter mathematics."""
 b=base;strong,weak=_graphs(cs,base=b);seen=set()
 def walk(path):
  if time.monotonic()>deadline:raise TimeoutError('Earlier AIC enumeration deadline; no qualification')
  if len(path)>=8 and len(path)%2==0 and path[0][1]==path[-1][1]and path[0][0]!=path[-1][0]:
   within=[path[k][0]==path[k+1][0]for k in range(0,len(path),2)]
   if any(within)and not all(within)and len({d for i,d in path})>=3:
    targets=b._common(cs,[path[0][0],path[-1][0]],path[0][1]);key=(path[0][1],tuple(sorted(targets)))
    if targets and key not in seen:seen.add(key);yield {'nodes':path,'targets':targets}
  if len(path)>=12:return
  edges=strong[path[-1]]if len(path)%2 else weak[path[-1]]
  for z in sorted(edges):
   if z not in path:yield from walk(path+[z])
 for start in sorted(strong):yield from walk([start])
