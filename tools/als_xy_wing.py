"""ALS-XY-Wing through three groups and direct outside-note refutations."""
def derive(p, cs, *, base, als):
 b=base;b._require(type(p)is dict and set(p)=={'kind','A','M','B','x','y','z'}and p['kind']=='als-xy-wing','Exact three-group ALS-XY-Wing required')
 groups={}
 for name in ('A','M','B'):
  q=p[name];b._require(type(q)is dict and set(q)=={'unit','unitIndex','cells','digits'},'Name each complete group and its unit')
  cells=b._cells(q['cells']);b._require(2<=len(cells)<=4 and cells==sorted(cells)and set(cells)<=b._unit(q)and all(i in cs for i in cells),'Two to four unsolved cells in one unit')
  ds=b._digits(q['digits'],len(cells)+1);b._require(ds==set().union(*(cs[i]for i in cells))and als._matching(cells,cs),'Every almost locked group has exactly one extra available number')
  groups[name]=(set(cells),ds)
 A,ad=groups['A'];M,md=groups['M'];B,bd=groups['B'];b._require(not(A&M or A&B or M&B),'This teaching selection uses three disjoint groups')
 x=b._integer(p['x'],10,'first linking number',1);y=b._integer(p['y'],10,'second linking number',1);z=b._integer(p['z'],10,'outside note',1)
 b._require(len({x,y,z})==3 and x in ad&md and y in md&bd and z in ad&bd and z not in md,'Two different middle links and a different common end number')
 places=lambda group,d:{i for i in group if d in cs[i]}
 b._require(all(j in b.PEERS[i]for i in places(A,x)for j in places(M,x))and all(j in b.PEERS[i]for i in places(B,y)for j in places(M,y)),'Every linking-number place across each group pair must see the others')
 b._require(len(M)==2 and all(2<=len(cs[i])<=3 and md-{x,y}<=cs[i]for i in M)and{x,y}<md,'The middle pair shares three numbers and both cells contain the third, so losing both links leaves one number')
 ends=places(A,z)|places(B,z);targets={(i,z)for i in cs if i not in A|M|B and z in cs[i]and all(i in b.PEERS[j]for j in ends)}
 b._require(targets,'Remove real outside notes that see every end-group place for the number')
 return targets,groups

def warning_state(grid,cs,*,base):
 b=base;forced=b._forced(grid,cs);claims={};starving=[]
 for i,d in forced:
  r,c=divmod(i,9)
  for key in [(0,r,c),(1,r,d-1),(2,c,d-1),(3,r//3*3+c//3,d-1)]:claims.setdefault(key,[]).append([i,d])
 for i,ds in cs.items():
  if not ds:starving.append([0,i//9,i%9])
 for n,u in enumerate(b.UNITS):
  for d in b.DIGITS-{grid[i]for i in u}:
   if not b._live(cs,u,d):starving.append([n//9+1,n%9,d-1])
 return {'starving':sorted(starving),'crowded':[{'constraint':list(k),'choices':sorted(v)}for k,v in sorted(claims.items())if len(v)>1]}

def trial(grid,cs,p,target,*,base,als):
 """Only the named group restrictions, stopping at the middle-pair warning."""
 b=base;targets,groups=derive(p,cs,base=b,als=als);i,z=b._choice(target);b._require((i,z)in targets,'Test an actual taught outside note')
 allowed=lambda i,d:d!=5 and not(i%9==0 and d in(1,4,7))and not(i%9==8 and d in(3,6,9))
 b._require(allowed(i,z),'Unsupported outside-cell guess')
 state=list(grid);state[i]=z;now={j:set(ds)&cs[j]for j,ds in b._candidates(state).items()};events=[{'op':'guess','choice':[i,z]}]
 def clean():
  s=warning_state(state,now,base=b);return not s['starving']and not s['crowded']
 b._require(clean(),'The initial assumption must not cause an unexplained warning')
 for name,d in [('A',p['x']),('B',p['y'])]:
  cells,ds=groups[name];union=set().union(*(now[j]for j in cells));b._require(union==ds-{z}and len(union)==len(cells)and als._matching(sorted(cells),now),'The end group must really become locked after the outside assumption')
  for j in sorted(groups['M'][0]):
   if d not in now.get(j,()):continue
   b._require(clean(),'Stop at the first actual model warning')
   b._require(allowed(j,d),'Unsupported middle note strike')
   b._require(all(j in b.PEERS[k]for k in cells if d in now[k]),'Middle removal must follow the named locked end group')
   now[j].remove(d);events.append({'op':'strike','choice':[j,d],'becauseLockedGroup':name})
   if name=='A':b._require(clean(),'Do not reach unrelated warnings before showing both links')
 final=warning_state(state,now,base=b);middle=groups['M'][0];one=groups['M'][1]-{p['x'],p['y']};b._require(len(one)==1 and all(now[j]==one for j in middle),'Both middle cells must visibly demand the same last number')
 b._require(not final['starving']and final['crowded']and all({q[0]for q in w['choices']}==middle and{q[1]for q in w['choices']}==one for w in final['crowded']),'Only the intended middle-pair crowded warning is permitted')
 return {'assumption':[i,z],'events':events,'expectedWarning':final,'remainingNotes':{str(i):sorted(ds)for i,ds in now.items()}}


def end_pair_already_suffices(p,cs,*,base):
 """Do not teach a third group when the two ends already prove ALS-XZ."""
 A=p['A']['cells'];B=p['B']['cells'];z=p['z']
 for d in set(p['A']['digits'])&set(p['B']['digits'])-{z}:
  if all(j in base.PEERS[i]for i in A if d in cs[i]for j in B if d in cs[j]):return True
 return False


def canonical(value):
 import json
 return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)


def validate(e,*,base,als,quality,unique_root):
 import re
 b=base;b._require(type(e)is dict and e.get('slug')=='als-xy-wing'and type(e.get('grid'))is str and re.fullmatch('[0-9]{81}',e['grid']),'Exact ALS-XY-Wing role and givens required');unique_root(e['grid']);g,cs=als.starting_position(e,base=b,technique='als-xy-wing')
 b._require(quality.earlier_als_xz(cs,[(i,d)for i in sorted(cs)for d in sorted(cs[i])],base=b)is None,'Finish all singly/doubly ALS-XZ cleanup before ALS-XY-Wing')
 targets,groups=derive(e['pattern'],cs,base=b,als=als);ordered=[list(q)for q in sorted(targets)];b._require(1<=len(ordered)<=4,'Choose a full target set that fits the teaching boards; never trim it');b._require(canonical(e.get('targets'))==canonical(ordered),'Show all and only the proved outside notes')
 planned=[trial(g,cs,e['pattern'],q,base=b,als=als)for q in ordered];b._require(canonical(e.get('trials'))==canonical(planned),'Each copy tests its outside note and only the two named locked-group restrictions')
 b._require(canonical(e.get('branchCoverage'))==canonical({'kind':'direct-outside-note-refutations','assumptions':ordered}),'One direct refutation for every outside note, not unrelated cell choices')
 cells=set().union(*(groups[k][0]for k in ['A','M','B']));frames=b._cell_frames(cells)|{b._frame(e['pattern'][k]['unit'],e['pattern'][k]['unitIndex'])for k in ['A','M','B']};labels=b._labels(cs,cells)
 b._appearance(e['frames'],frames,4,'All three group frames');b._appearance(e['labels'],labels,3,'All actual group notes')
 return g,cs


def expected_checkpoint(e,name,*,base,als):
 b=base;g,starting=als.starting_position(e,base=b,technique='als-xy-wing');count=len(e['trials']);final=name=='final';done=count if final else 0 if name=='initial'else int(name.split('-')[1]);pre_removed={tuple(q)for w in e['startingCleanup']for q in w['eliminations']};boards=[]
 for slot in range(done+1):
  filled=g.copy();removed=set(pre_removed)
  if slot:
   for event in e['trials'][slot-1]['events']:
    i,d=event['choice']
    if event['op']=='guess':filled[i]=d
    else:removed.add((i,d))
  elif final:removed.update(map(tuple,e['targets']))
  notes={i:{d for d in ds if(i,d)not in removed}for i,ds in b._candidates(filled).items()};w=warning_state(filled,notes,base=b);crowded=[q['constraint']for q in w['crowded']];singles=len(b._forced(filled,notes));valid=not(w['starving']or crowded)
  boards.append({'slot':slot,'host':None,'overlays':[],'fills':[d-1 for d in filled],'notes':[(i,d)not in removed for i in range(81)for d in range(1,10)],'fixes':[bool(d)for d in g],'status':('definite'if singles else'dilemma')if valid else'invalid','valid':valid,'singles':singles,'warnings':{'starving':len(w['starving']),'crowded':len(crowded),'uniqueness':0,'conflict':0,'warningCells':0,'conflictGroups':0},'crowdedConstraints':crowded,'starvingConstraints':w['starving'],'uniquenessGroups':[]})
 return {'boards':boards,'boardCount':done+1,'canUndo':bool(e['startingCleanup'])or name!='initial','canRedo':False,'redo':None,'displaySlot':0 if name in ['initial','final']else done}


def validate_checkpoints(e,*,base,als):
 names=['initial',*[f'copy-{k}-result'for k in range(1,len(e['trials'])+1)],'final'];actual=e.get('coreCheckpoints');base._require(type(actual)is dict and set(actual)==set(names),'Every actual full-state Core checkpoint is required')
 for name in names:
  expected=expected_checkpoint(e,name,base=base,als=als);base._require(expected['boards'][0]['valid']and all(not q['valid']for q in expected['boards'][1:]),'Root stays valid; every copied assumption ends only in its proved middle-pair warning')
  base._require(canonical(actual[name])==canonical(expected),'Core checkpoint has hidden fills/notes, wrong warnings/history/selection or a missing board: '+name)
