"""Teach the two-shared-cell Sue de Coq reason with two impossible pair fills.

This named exception never changes ordinary complete-choice/single-fill stories.
"""
import json,re,math

def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)

def warning_state(grid,*,base):
 b=base;cs=b._candidates(grid);forced=b._forced(grid,cs);starving=[];crowded=[]
 for i,ds in cs.items():
  if not ds:starving.append([0,i//9,i%9])
  if len({d for j,d in forced if j==i})>1:crowded.append([0,i//9,i%9])
 for n,u in enumerate(b.UNITS):
  for d in range(1,10):
   if d not in{grid[i]for i in u}and not b._live(cs,u,d):starving.append([n//9+1,n%9,d-1])
   if len([(i,v)for i,v in forced if i in u and v==d])>1:crowded.append([n//9+1,n%9,d-1])
 return {'valid':not(starving or crowded),'singles':len(forced),'uniqueness':0,'warningCells':0,'starving':len(starving),'crowded':len(crowded),'conflict':0,'conflictGroups':0,'starvingConstraints':sorted(starving),'crowdedConstraints':sorted(crowded),'emptyCells':sorted(i for i,ds in cs.items()if not ds)}

def derive(e,*,base,sue):
 b=base;g=list(map(int,e['grid']));cs=b._candidates(g);b._consistent(g,cs);b._require(not b._forced(g,cs),'Start at Dilemma, not a chain of introductory singles');p=e['pattern'];targets,frames,labels=sue.derive(p,cs,base=b);shared=p['intersection'];b._require(len(shared)==2 and not p['residualDigits'],'This demonstration needs exactly two shared cells and two disjoint pairs');u=b.UNITS[p['line']['index']+(9 if p['line']['kind']=='column'else 0)];box=b.UNITS[18+p['box']];b._require(set(cs)&u&box==set(shared),'Exactly two empty cells in the shared part of the line and box');b._require(any(i in u-box for i,d in targets)and any(i in box-u for i,d in targets),'Every example must remove notes in BOTH line and box');cover={'kind':'sue-de-coq-two-pair-refutations','sharedCells':shared,'linePair':p['lineDigits'],'boxPair':p['boxDigits']};b._require(canonical(e.get('branchCoverage'))==canonical(cover),'Show the two bad shared-cell pairs, not unrelated exhaustive guesses');branches=e.get('branches');b._require(type(branches)is list and len(branches)==2,'Exactly two bad-pair copies required');outcomes=[]
 for name,raw in zip(['line','box'],branches):
  b._require(type(raw)is list and len(raw)==2,'Only the two named shared-cell fills are allowed');branch=[b._choice(q)for q in raw];b._require([i for i,d in branch]==shared and {d for i,d in branch}==set(p[name+'Digits']),'Fill both numbers of this pair in the two shared cells');state=g.copy()
  for k,(i,d)in enumerate(branch):
   b._require(sue._wheel_ok(i,d),'No five or offscreen guess');current=b._candidates(state);b._require(d in current.get(i,()),'Both fills must be actual available choices');state[i]=d
   if k==0:
    b._consistent(state,b._candidates(state));b._require(warning_state(state,base=b)['valid'],'The first fill must remain valid; this copy demonstrates the completed bad pair')
  w=warning_state(state,base=b);empty=p[name+'Cell'];b._require(w['emptyCells']==[empty]and w['starvingConstraints']==[[0,empty//9,empty%9]],'The named outside cell must have no digit left, not a different unexplained starvation');outcomes.append({'kind':'empty-outside-cell','cell':empty,'warnings':w})
 b._require(all(sue._wheel_ok(i,d)for i,d in targets),'Do not strike five or offscreen notes');return targets,frames,labels,outcomes

def validate(e,*,base,sue):
 b=base
 try:
  b._require(type(e)is dict and e.get('slug')=='sue-de-coq'and type(e.get('grid'))is str and re.fullmatch('[0-9]{81}',e['grid']),'Exact Sue de Coq grid and namespace required');targets,frames,labels,outcomes=derive(e,base=b,sue=sue);p=e['pattern'];u=b.UNITS[p['line']['index']+(9 if p['line']['kind']=='column'else 0)];box=b.UNITS[18+p['box']];ordered=sorted((i,d)for i,d in targets if i in u-box)+sorted((i,d)for i,d in targets if i in box-u);b._require(len(ordered)==len(targets)and canonical(e.get('targets'))==canonical([list(q)for q in ordered]),'Preserve all line AND box eliminations, in line-then-box order');b._appearance(e['frames'],frames,4,'Sue de Coq four-cell frames');b._appearance(e['labels'],labels,3,'Sue de Coq four-cell notes');b._require(canonical(e.get('branchOutcomes'))==canonical(outcomes),'Declare every actual empty-cell and additional warning exactly')
 except(KeyError,TypeError,IndexError,AttributeError)as ex:raise ValueError('Malformed Sue de Coq pair-refutation example')from ex

def validate_story(data,e,*,base,sue):
 b=base;validate(e,base=b,sue=sue);g=list(map(int,e['grid']));cs=b._candidates(g);targets=set(map(tuple,e['targets']));p=data.get('presentation',{});checks=data.get('expected',{});branches=e['branches'];cell=lambda i:{'part':'cell','cell':[i//9,i%9]};slot=lambda n:{'part':'slot','slot':n};expected={'initialStatus':'dilemma','boards':3,'validSlots':[0],'overlays':[],'slotFills':[[k,i//9,i%9,d]for k,branch in enumerate(branches,1)for i,d in branch],'fills':[[i//9,i%9,d]for i,d in enumerate(g)],'notes':[[i//9,i%9,d,(i,d)not in targets]for i in sorted(cs)for d in sorted(cs[i])],'revealFrameCount':len(e['frames']),'revealLabelCount':len(e['labels']),'emptyCellWarnings':[{'slot':k,'cell':outcome['cell'],'state':outcome['warnings']}for k,outcome in enumerate(e['branchOutcomes'],1)]}
 b._require(canonical(checks)==canonical(expected),'Assert all Root cells/notes, the two bad pairs, and every warning; no valid-copy or overlay substitution');b._require(data.get('grid')==e['grid']and data.get('style')=='chill'and data.get('setup')==[],'Actual starting grid and normal Chill Mode; no hidden setup');b._require(p.get('choiceReveal')=={'start':500,'frames':e['frames'],'labels':e['labels']},'Show all four cells and their real notes before either copy');frames=data.get('frames',[]);events=[f for f in frames if f.get('do')in{'tap','down','move','ready','up'}];wanted=[]
 for k,branch in enumerate(branches):
  if k:wanted.append(('tap',slot(1),1))
  wanted.append(('tap',slot(k+2),1))
  for i,d in branch:
   r,c=divmod(d-1,3);wanted.extend([('down',cell(i),None),('move',{**cell(i),'offset':[1.2*(c-1),1.2*(r-1)]},None),('ready',None,d),('up',None,None)])
 wanted.append(('tap',slot(1),1))
 for i,d in e['targets']:
  r,c=divmod(d-1,3);dx,dy=c-1,r-1;scale=1.617/(math.sqrt(2)if dx and dy else 1);wanted.extend([('down',cell(i),440),('move',{**cell(i),'offset':[scale*dx,scale*dy]},None),('up',None,None)])
 actual=[(f['do'],f.get('at'),f.get('count',1)if f['do']=='tap'else f.get('digit')if f['do']=='ready'else f.get('inputDelay')if f['do']=='down'else None)for f in events];b._require(canonical(actual)==canonical(wanted),'Exactly two named wheel fills per bad pair, return to Root, then all quick strikes; no extra input or overlay')
 previous=-1
 for n,f in enumerate(frames):
  b._require(f.get('do')in{'hover','tap','depart','hide','down','move','ready','up'},'No unsupported hidden action');t=f.get('time');ms=f.get('ms',0);b._require(type(t)is int and t>previous and type(ms)is int and ms>=0,'Strict input times and motion durations');previous=t
  if n+1<len(frames):b._require(t+ms<=frames[n+1]['time'],'Finish each motion before the next input')
 b._require(type(p.get('duration'))is int and p['duration']>=previous+frames[-1].get('ms',0),'Finish all input');times=p.get('trialFrames');b._require(type(times)is list and len(times)==2 and all(type(t)is int for t in times),'One actual warning view for each pair')
 for k,t in enumerate(times):
  start=next(n for n,f in enumerate(frames)if f['do']=='tap'and f.get('at')==slot(k+2));end=next(n for n in range(start+1,len(frames))if frames[n]['do']=='tap'and frames[n].get('at')==slot(1));up=max(f['time']for f in frames[start:end]if f['do']=='up');b._require(up+500<=t<frames[end]['time'],'Inspect the completed bad pair before returning to Root');b._require(not any(c['start']<=t<=c['end']+200 for c in p.get('captions',[])),'The actual warning must be unobscured')
