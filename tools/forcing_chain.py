"""Independent start/link/prefix checks for multiple forcing-chain candidates."""
import json,time
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def position(e,*,v,earlier):
 b=v._intermediate;q=v._alsxy_quality;g=list(map(int,e['grid']));cs={i:set(ds)for i,ds in b._candidates(g).items()};raw=e['startingCleanup'];b._require(type(raw)is list and len(raw)<=32,'Bounded proved starting notes');deadline=time.monotonic()+60
 ordinary=lambda:v._expert_prior.deductions(g,cs,unique=True,include_x=True,include_xy=True,include_aic=True,include_grouped=True,include_als=True,deadline=deadline)
 for step in raw:
  b._require(type(step)is dict and 'placement'not in step,'No hidden starting fill');b._consistent(g,cs)
  if 'completeALSProof'in step:
   w=step['completeALSProof'];tech='als-chain'if w.get('kind')=='general-four-als-chain'else w['technique'];b._require(set(step)=={'technique','completeALSProof','eliminations'}and step['technique']==tech and step['eliminations']==[w['target']],'Exact earlier ALS removal')
   if tech=='als-chain':v._death_four.prove(w,cs,base=b,quality=q,group_check=v._death_start.group)
   else:v._death_start.complete_proof(w,cs,base=b,quality=q)
   i,d=w['target'];cs[i].remove(d)
  elif step.get('technique')=='death-blossom':
   b._require(set(step)=={'technique','pattern','eliminations'},'Exact earlier Death Blossom');targets=v._death.derive(step['pattern'],cs,base=b,quality=q);b._require(step['eliminations']==[list(p)for p in sorted(targets)],'Complete earlier Death Blossom removal')
   for i,d in targets:cs[i].remove(d)
  else:
   w=next((w for w in ordinary()if canonical(v._expert_prior.ordinary.observed_witness(g,cs,w))==canonical(step)),None);b._require(w is not None,'Unproved earlier deduction');v._expert_prior.ordinary.apply_deduction(g,cs,w)
 b._consistent(g,cs);b._require(not b._forced(g,cs),'Start at zero-single Dilemma');b._require(next(ordinary(),None)is None,'Earlier published method remains');b._require(q.earlier_als_xz(cs,[(i,d)for i in cs for d in cs[i]],base=b)is None,'Earlier two-group ALS remains');b._require(v._death_start.shorter_three(cs,base=b,quality=q,deadline=deadline)is None,'Earlier three-group ALS remains');b._require(v._death_four.earlier(cs,base=b,quality=q,deadline=deadline)is None,'Earlier four-group ALS remains');b._require(earlier.death(cs,b=b,quality=q,proof=v._death,deadline=deadline)is None,'Earlier Death Blossom remains');v.unique_solution(e['grid']);return g,cs

def links(p,cs,*,b):
 stem=b._integer(p['stem'],81,'central cell');trials=p['trials'];b._require(3<=len(cs[stem])<=4 and [q['assumption']for q in trials]==[[stem,d]for d in sorted(cs[stem])],'Every actual central note');ends=[];inside={stem}
 for trial in trials:
  previous=tuple(trial['assumption']);moves=[list(previous)]
  for link in trial['links']:
   b._require(set(link)=={'from','off','on','strong'}and link['from']==list(previous),'Continuous explicit link');a=b._choice(link['from']);off=b._choice(link['off']);on=b._choice(link['on']);b._require(all(d in cs.get(i,())for i,d in [a,off,on]),'Every original chain note must be live');b._require(a!=off and(a[0]==off[0]or a[1]==off[1]and off[0]in b.PEERS[a[0]]),'The preceding true note rules out the next note');s=link['strong']
   if s['kind']=='cell':b._require(set(s)=={'kind','cell','digits'}and off[0]==on[0]==s['cell']and off[1]!=on[1]and cs[on[0]]==set(s['digits'])=={off[1],on[1]},'A real original two-note cell')
   else:b._require(s['kind']=='unit'and set(s)=={'kind','unit','digit','cells'}and type(s['unit'])is int and 0<=s['unit']<27 and off[1]==on[1]==s['digit']and set(s['cells'])=={off[0],on[0]}==b._live(cs,b.UNITS[s['unit']],on[1]),'A real original two-place unit')
   previous=on;moves.append(list(on));inside.add(on[0])
  b._require(moves==trial['moves'],'Only the named linked fills');ends.append(previous)
 z=ends[0][1];b._require(all(d==z for i,d in ends),'Every chain reaches the same digit');targets={(i,z)for i in cs if i not in inside and z in cs[i]and all(i in b.PEERS[j]for j,d in ends)};b._require(p['targets']==[list(q)for q in sorted(targets)]and targets,'Keep all common endpoint removals');return targets

def expected_board(g0,removed0,filled,removed,*,v):
 b=v._intermediate;cs={i:{d for d in ds if(i,d)not in removed}for i,ds in b._candidates(filled).items()};w=v._alsxy.warning_state(filled,cs,base=b);valid=not w['starving']and not w['crowded'];singles=len(b._forced(filled,cs));return {'host':None,'overlays':[],'fills':[d-1 for d in filled],'fixes':[bool(d)for d in g0],'notes':[(i,d)not in removed for i in range(81)for d in range(1,10)],'status':'invalid'if not valid else'solved'if not cs else'definite'if singles else'dilemma','valid':valid,'singles':singles,'warnings':{'starving':len(w['starving']),'crowded':len(w['crowded']),'uniqueness':0,'conflict':0,'warningCells':0,'conflictGroups':0},'crowdedConstraints':[q['constraint']for q in w['crowded']],'starvingConstraints':w['starving'],'uniquenessGroups':[]}

def demonstrations(e,*,context,earlier):
 v=context;b=v._intermediate;b._require(e.get('slug')=='forcing-chain'and type(e.get('grid'))is str and len(e['grid'])==81 and set(e['grid'])<=set('0123456789'),'Exact Forcing Chain grid');b._require(e.get('mode')in ['verity','contradiction'],'Declared chain form');g,cs=position(e,v=v,earlier=earlier);p=e['pattern'];b._require(type(p)is dict and set(p)=={'kind','stem','targets','trials','complementaryContradiction'}and p['kind']=='multiple-forcing-chain','Original multiple-chain certificate');targets=links(p,cs,b=b)
 if e['mode']=='verity':
  b._require(p['complementaryContradiction']is None,'No unused contradiction illustration');copies=[{'events':[{'op':'guess'if j==0 else'forced','choice':q}for j,q in enumerate(t['moves'])]}for t in p['trials']]
 else:
  t=p['complementaryContradiction'];b._require(type(t)is dict and set(t)=={'assumption','events','reverseOrder','expectedWarning','reason'}and tuple(t['assumption'])in targets and t['events'][0]=={'op':'guess','choice':t['assumption']},'Test the actual removed note');b._require(sorted(t['reverseOrder'])==list(range(len(p['trials']))),'Every original path is declared');copies=[{'events':t['events']}]
 for copy in copies:
  state=g.copy();now={i:set(ds)for i,ds in cs.items()};progress=[len(t['links'])-1 for t in p['trials']];used=set()
  for k,event in enumerate(copy['events']):
   b._require(set(event)==({'op','choice'}if e['mode']=='verity'or k==0 else{'op','choice','reverseChain'}),'Exact recorded chain event');i,d=b._choice(event['choice']);b._require(d in now.get(i,())and(event['op']=='guess'if k==0 else event['op']=='forced'and(i,d)in b._forced(state,now)),'Only the starting note is assumed; every later fill is forced')
   if e['mode']=='contradiction'and k:
    n=b._integer(event['reverseChain'],len(p['trials']),'reverse path');path=p['trials'][n]['links']
    while progress[n]>=0 and state[path[progress[n]]['off'][0]]==path[progress[n]]['off'][1]:progress[n]-=1
    b._require(progress[n]>=0 and event['choice']==path[progress[n]]['off'],'Follow only the same original chain backwards');on=path[progress[n]]['on'];b._require(state[on[0]]not in(0,on[1])or any(state[j]==on[1]for j in b.PEERS[on[0]]),'The original two-place partner must be out');progress[n]-=1;used.add(n)
   state[i]=d;now={j:set(ds)&cs[j]for j,ds in b._candidates(state).items()};w=v._alsxy.warning_state(state,now,base=b)
   if e['mode']=='verity':
    b._require(not w['starving']and not w['crowded'],'No unrelated warning on a shared-result copy');done=all(state[j]!=x and x not in now.get(j,())for j,x in targets);b._require(done==(k==len(copy['events'])-1),'Stop as soon as every shared target is gone')
   elif k<len(copy['events'])-1:b._require(not w['starving']and not w['crowded'],'Stop at the first actual warning')
  if e['mode']=='contradiction':b._require(len(used)>=2 and not w['starving']and len(w['crowded'])==1 and len(w['crowded'][0]['choices'])==2 and w==p['complementaryContradiction']['expectedWarning'],'Only the exact two-forced-entries warning')
  copy['expectedWarning']=w
 return g,cs,copies

def validate(e,*,context,earlier):
 b=context._intermediate;g,cs,copies=demonstrations(e,context=context,earlier=earlier);b._require(canonical(e.get('demonstrations'))==canonical(copies),'The declared copied-board argument must equal its proof');p=e['pattern'];cells={p['stem']}|{i for i,d in p['targets']};frames=set();literals=set()
 for t in p['trials']:
  literals.add(tuple(t['assumption']))
  for link in t['links']:
   literals.update(tuple(link[k])for k in ['from','off','on']);s=link['strong']
   if s['kind']=='unit':frames.add(b._frame(('row','column','box')[s['unit']//9],s['unit']%9))
 cells.update(i for i,d in literals);frames|=b._cell_frames(cells);b._require(e['frames']==[list(q)for q in sorted(frames)]and e['labels']==[list(q)for q in sorted(b._labels(cs,cells))],'Only the real central notes, chain links and target');expected_names={'initial','final'}|{f'copy-{k}-result'for k in range(1,len(copies)+1)};b._require(set(e.get('coreCheckpoints',{}))==expected_names,'Every actual full-state checkpoint');excluded={tuple(q)for step in e['startingCleanup']for q in step['eliminations']};states={0:(g.copy(),set(excluded))}
 def snap(selected):
  boards=[{'slot':k,**expected_board(g,excluded,*states[k],v=context)}for k in sorted(states)];return {'boards':boards,'boardCount':len(boards),'canUndo':bool(excluded)or len(boards)>1,'canRedo':False,'redo':None,'displaySlot':selected}
 b._require(canonical(e['coreCheckpoints']['initial'])==canonical(snap(0)),'Initial Core state differs')
 for k,copy in enumerate(copies,1):
  filled=g.copy();states[k]=(filled,set(excluded))
  for event in copy['events']:i,d=event['choice'];filled[i]=d
  b._require(canonical(e['coreCheckpoints'][f'copy-{k}-result'])==canonical(snap(k)),'Core copy fills/notes/warnings/history differ')
 states[0][1].update(map(tuple,p['targets']));b._require(canonical(e['coreCheckpoints']['final'])==canonical(snap(0)),'Original removal or retained copied-board state differs');return g,cs,copies
