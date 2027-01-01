"""Independent dependency and start checks for actual forced-fill nets."""
from itertools import combinations
import json,time
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def position(e,*,v,earlier,chains):
 b=v._intermediate;q=v._alsxy_quality;g=list(map(int,e['grid']));cs={i:set(ds)for i,ds in b._candidates(g).items()};raw=e['startingCleanup'];b._require(type(raw)is list and len(raw)<=32,'Bounded proved starting notes');deadline=time.monotonic()+60
 ordinary=lambda:v._expert_prior.deductions(g,cs,unique=True,include_x=True,include_xy=True,include_aic=True,include_grouped=True,include_als=True,deadline=deadline)
 for step in raw:
  b._require(type(step)is dict and 'placement'not in step,'No hidden starting fill');b._consistent(g,cs)
  if 'completeALSProof'in step:
   w=step['completeALSProof'];tech='als-chain'if w.get('kind')=='general-four-als-chain'else w['technique'];b._require(set(step)=={'technique','completeALSProof','eliminations'}and step['technique']==tech and step['eliminations']==[w['target']],'Exact earlier ALS removal')
   if tech=='als-chain':v._death_four.prove(w,cs,base=b,quality=q,group_check=v._death_start.group)
   else:v._death_start.complete_proof(w,cs,base=b,quality=q)
   i,d=w['target'];cs[i].remove(d)
  elif step.get('technique')=='forcing-chain':
   b._require(set(step)=={'technique','completeForcingProof','eliminations'},'Exact earlier Forcing Chain proof');target=chains.prove(step['completeForcingProof'],cs,b=b);b._require(canonical(step['eliminations'])==canonical([list(target)]),'Exact earlier Forcing Chain removal');i,d=target;cs[i].remove(d)
  elif step.get('technique')=='death-blossom':
   b._require(set(step)=={'technique','pattern','eliminations'},'Exact earlier Death Blossom');targets=v._death.derive(step['pattern'],cs,base=b,quality=q);b._require(step['eliminations']==[list(p)for p in sorted(targets)],'Complete earlier Death Blossom removal')
   for i,d in targets:cs[i].remove(d)
  else:
   w=next((w for w in ordinary()if canonical(v._expert_prior.ordinary.observed_witness(g,cs,w))==canonical(step)),None);b._require(w is not None,'Unproved earlier deduction');v._expert_prior.ordinary.apply_deduction(g,cs,w)
 b._consistent(g,cs);b._require(not b._forced(g,cs),'Start at zero-single Dilemma');b._require(next(ordinary(),None)is None,'Earlier published method remains');b._require(q.earlier_als_xz(cs,[(i,d)for i in cs for d in cs[i]],base=b)is None,'Earlier two-group ALS remains');b._require(v._death_start.shorter_three(cs,base=b,quality=q,deadline=deadline)is None,'Earlier three-group ALS remains');b._require(v._death_four.earlier(cs,base=b,quality=q,deadline=deadline)is None,'Earlier four-group ALS remains');b._require(earlier.death(cs,b=b,quality=q,proof=v._death,deadline=deadline)is None,'Earlier Death Blossom remains');b._require(chains.earlier(cs,b=b,deadline=deadline)is None,'Earlier original-link Forcing Chain remains');v.unique_solution(e['grid']);return g,cs

def conflicts(choice,other,*,b):
 i,d=choice;j,x=other
 return(i==j and d!=x)or(d==x and j in b.PEERS[i])

def requirements(i,d,cs,*,b):
 out=[{'kind':'cell','cell':i,'digit':d,'removed':[[i,x]for x in sorted(cs[i]-{d})]}]
 for n,u in enumerate(b.UNITS):
  if i in u:out.append({'kind':'unit','unit':n,'digit':d,'removed':[[j,d]for j in sorted(u)if j!=i and d in cs.get(j,())]})
 return out

def covered(removed,parents,placed,*,b):
 return all(any(conflicts(placed[p],q,b=b)for p in parents)for q in removed)

def demonstrations(e,*,context,earlier,chains):
 b=context._intermediate;g,cs=position(e,v=context,earlier=earlier,chains=chains);p=e['pattern'];b._require(type(p)is dict and set(p)=={'kind','stem','targets','cases'}and p['kind']=='forced-fill-net','A declared forced-fill net');stem=b._integer(p['stem'],81,'central cell');b._require(stem in cs and 3<=len(cs[stem])<=4,'A real3/4-note central cell');cases=p['cases'];b._require(type(cases)is list and len(cases)==len(cs[stem])and[case[0]['choice']for case in cases]==[[stem,d]for d in sorted(cs[stem])],'Every original central choice, in note order');ends=[];inside={stem};has_join=False;declared=[b._choice(q)for q in p['targets']];b._require(declared and len(declared)==len(set(declared)),'Distinct original target notes')
 for case in cases:
  b._require(type(case)is list and 1<=len(case)<=7,'Retain only short necessary dependency paths');state=g.copy();placed=[]
  for j,node in enumerate(case):
   choice=b._choice(node['choice']);i,d=choice;now={i:set(ds)&cs[i]for i,ds in b._candidates(state).items()};b._require(d in now.get(i,())and(not j or choice in b._forced(state,now)),'Only the starting assumption may be a guess')
   if not j:b._require(set(node)=={'choice','parents','kind'}and node['parents']==[]and node['kind']=='assumption','One explicit starting assumption')
   else:
    fields={'choice','kind','digit','parents','removed'}|({'cell'}if node['kind']=='cell'else{'unit'});b._require(set(node)==fields,'Exact dependency fields');parents=node['parents'];b._require(type(parents)is list and parents==sorted(set(parents))and parents and all(type(k)is int and 0<=k<j for k in parents),'Earlier distinct supporting placements only');reasons=requirements(i,d,cs,b=b);wanted={k:node[k]for k in node if k not in['choice','parents']};b._require(any(canonical(wanted)==canonical(reason)for reason in reasons),'The reason uses the original cell notes or original unit homes');b._require(covered(node['removed'],parents,placed,b=b),'Every ruled-out original note needs a stated parent')
    for size in range(len(parents)):
     for subset in combinations(range(j),size):b._require(not any(covered(r['removed'],subset,placed,b=b)for r in reasons),'A smaller support already forces this move; do not invent a join')
    has_join=has_join or len(parents)>=2
   placed.append(choice);inside.add(i);state[i]=d;now={i:set(ds)&cs[i]for i,ds in b._candidates(state).items()};warning=context._alsxy.warning_state(state,now,base=b);b._require(not warning['starving']and not warning['crowded'],'Keep every prefix valid; stop before unrelated warnings');done=all(state[t]!=value and value not in now.get(t,())for t,value in declared);b._require(done==(j==len(case)-1),'Stop when the full conclusion is first reached; no forced-fill side trip')
  needed={len(case)-1};pending=list(needed)
  while pending:
   for k in case[pending.pop()]['parents']:
    if k not in needed:needed.add(k);pending.append(k)
  b._require(needed==set(range(len(case))),'No irrelevant forced-fill side trips');ends.append(tuple(case[-1]['choice']))
 b._require(has_join,'A unary chain is not a Forcing Net');z=ends[0][1];b._require(all(d==z for i,d in ends),'Each case reaches the same digit');targets={(i,z)for i in cs if i not in inside and z in cs[i]and all(i in b.PEERS[j]for j,d in ends)};b._require(targets and p['targets']==[list(q)for q in sorted(targets)],'Keep all common endpoint eliminations');b._require(all(d!=5 and not(i%9==0 and d in[1,4,7])and not(i%9==8 and d in[3,6,9])for i,d in[case[0]['choice']for case in cases]+p['targets']),'Unsupported first guess or note strike');return g,cs,cases

def geometry(p,cs,*,b):
 cells={p['stem']}|{i for i,d in p['targets']};frames=set()
 for case in p['cases']:
  for node in case:
   cells.add(node['choice'][0]);cells.update(i for i,d in node.get('removed',[]))
   if node['kind']=='unit':n=node['unit'];frames.add(b._frame(('row','column','box')[n//9],n%9))
 return frames|b._cell_frames(cells),b._labels(cs,cells)

def validate(e,*,context,earlier,chains,board_model):
 b=context._intermediate;b._require(e.get('slug')=='forcing-net'and type(e.get('grid'))is str and len(e['grid'])==81 and set(e['grid'])<=set('0123456789'),'Exact Forcing Net grid');g,cs,cases=demonstrations(e,context=context,earlier=earlier,chains=chains);frames,labels=geometry(e['pattern'],cs,b=b);b._require(e['frames']==[list(q)for q in sorted(frames)]and e['labels']==[list(q)for q in sorted(labels)],'Only real starting choices and dependency places are highlighted');names={'initial','final'}|{f'copy-{k}-result'for k in range(1,len(cases)+1)};b._require(set(e.get('coreCheckpoints',{}))==names,'Every actual Core checkpoint required');removed={tuple(q)for w in e['startingCleanup']for q in w['eliminations']};states={0:(g.copy(),set(removed))}
 def snapshot(selected):
  boards=[{'slot':k,**board_model(g,removed,*states[k],v=context)}for k in sorted(states)];b._require(all(q['valid']for q in boards),'All net copies stay valid');return {'boards':boards,'boardCount':len(boards),'canUndo':bool(removed)or len(boards)>1,'canRedo':False,'redo':None,'displaySlot':selected}
 b._require(canonical(e['coreCheckpoints']['initial'])==canonical(snapshot(0)),'Initial actual Core state mismatch')
 for k,case in enumerate(cases,1):
  filled=g.copy();states[k]=(filled,set(removed))
  for node in case:i,d=node['choice'];filled[i]=d
  b._require(canonical(e['coreCheckpoints'][f'copy-{k}-result'])==canonical(snapshot(k)),'Copied net Core state/history/fills/notes/warnings mismatch')
 states[0][1].update(map(tuple,e['pattern']['targets']));b._require(canonical(e['coreCheckpoints']['final'])==canonical(snapshot(0)),'Original conclusion or retained copies mismatch');return g,cs,cases
