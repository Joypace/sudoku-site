"""Four almost locked groups: first contains Z, or the last must contain Z."""
import re,json
canonical=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)

def derive(p,cs,*,base,quality):
 b=base;b._require(type(p)is dict and set(p)=={'kind','groups','links','z'}and p['kind']=='four-als-chain'and len(p['groups'])==4 and len(p['links'])==3,'Four groups and three links required');groups=p['groups'];links=[b._integer(x,10,'link',1)for x in p['links']];z=b._integer(p['z'],10,'end number',1);seen=set()
 for g in groups:
  b._require(type(g)is dict and set(g)=={'unit','unitIndex','cells','digits'},'Exact chain group required');group_cells=b._cells(g['cells']);b._digits(g['digits'],len(group_cells)+1)
  cells=g['cells'];ds=set(g['digits']);b._require(cells==sorted(set(cells))and 1<=len(cells)<=3 and set(cells)<=b._unit(g)and all(i in cs for i in cells),'Live group in one unit required');b._require(not seen&set(cells),'Disjoint teaching groups');seen.update(cells);b._require(ds==set().union(*(cs[i]for i in cells))and len(ds)==len(cells)+1 and quality.matching(cells,cs),'Each group needs one extra number and a valid assignment')
 b._require(sum(len(g['cells'])>1 for g in groups)>=2 and any(len(g['cells'])==3 for g in groups),'Do not relabel a chain of ordinary bivalue cells')
 places=lambda g,d:{i for i in g['cells']if d in cs[i]}
 for k,x in enumerate(links):
  b._require(x in set(groups[k]['digits'])&set(groups[k+1]['digits'])and (not k or x!=links[k-1]),'Different adjacent linking numbers');b._require(all(j in b.PEERS[i]for i in places(groups[k],x)for j in places(groups[k+1],x)),'All places across a link must see each other')
 b._require(z in set(groups[0]['digits'])&set(groups[-1]['digits'])and z not in (links[0],links[-1]),'End number differs from the end links')
 end=places(groups[0],z)|places(groups[-1],z);targets={(i,z)for i in cs if i not in seen and z in cs[i]and all(i in b.PEERS[j]for j in end)};b._require(targets,'Real outside targets required');return targets

def trials(grid,cs,p,*,base,quality,warning):
 b=base;targets=derive(p,cs,base=b,quality=quality);groups=p['groups'];links=p['links'];z=p['z'];allowed=lambda i,d:d!=5 and not(i%9==0 and d in(1,4,7))and not(i%9==8 and d in(3,6,9))
 b._require(1<=len(targets)<=4 and all(allowed(i,d)for i,d in targets),'Keep every target and supported final strikes')
 starts=[i for i in groups[0]['cells']if z in cs[i]];b._require(1<=len(starts)<=3 and all(allowed(i,z)for i in starts),'All first-group Z places must fit supported copies')
 def clean(g,now):
  w=warning(g,now,base=b);b._require(not w['starving']and not w['crowded'],'Only valid prefixes/results fit this verity design')
 out=[]
 for i in starts:
  g=grid.copy();g[i]=z;now={j:ds&cs[j]for j,ds in b._candidates(g).items()};clean(g,now);b._require(not any(d in now.get(j,())for j,d in targets),'Every first-group placement rules out all targets')
  out.append({'meaning':'Z in first group','events':[{'op':'guess','choice':[i,z]}],'remainingNotes':{str(j):sorted(v)for j,v in now.items()}})
 now={i:set(v)for i,v in cs.items()};events=[]
 for i in starts:
  now[i].remove(z);events.append({'op':'strike','choice':[i,z],'role':'stated-group-assumption'});clean(grid,now)
 for k,x in enumerate(links):
  A,B=groups[k],groups[k+1];ds=set().union(*(now[i]for i in A['cells']));b._require(len(ds)==len(A['cells'])and quality.matching(A['cells'],now)and x in ds,'Losing the incoming number locks this group and forces use of the next link')
  for j in B['cells']:
   if x not in now[j]:continue
   b._require(allowed(j,x),'Unsupported chain-note strike');b._require(all(j in b.PEERS[i]for i in A['cells']if x in now[i]),'Strike follows only this locked group');now[j].remove(x);events.append({'op':'strike','choice':[j,x],'becauseLockedGroup':k});clean(grid,now)
 last=groups[-1];ds=set().union(*(now[i]for i in last['cells']));b._require(len(ds)==len(last['cells'])and z in ds and quality.matching(last['cells'],now),'The final locked group must contain Z')
 for i,d in sorted(targets):
  b._require(d in now[i]and all(i in b.PEERS[j]for j in last['cells']if d in now[j]),'Final removal follows the last group');now[i].remove(d);events.append({'op':'strike','choice':[i,d],'becauseLockedGroup':3});clean(grid,now)
 out.append({'meaning':'NO Z in first group','events':events,'remainingNotes':{str(j):sorted(v)for j,v in now.items()}});return out

def validate(e,*,base,quality,prior,starting,warning,unique_root):
 b=base;b._require(type(e)is dict and e.get('slug')=='als-chain'and type(e.get('grid'))is str and re.fullmatch('[0-9]{81}',e['grid']),'Exact ALS Chain namespace and grid required');unique_root(e['grid']);g,cs=starting.position(e,base=b,quality=quality,prior=prior)
 targets=derive(e['pattern'],cs,base=b,quality=quality);b._require(canonical(e.get('targets'))==canonical([list(q)for q in sorted(targets)]),'Keep every actual endpoint target');planned=trials(g,cs,e['pattern'],base=b,quality=quality,warning=warning)
 b._require(canonical(e.get('trials'))==canonical(planned),'Copies exhaust the first-group number places, then its whole no-number assumption; later strikes must follow the named locked groups')
 z=e['pattern']['z'];places=[[i,z]for i in e['pattern']['groups'][0]['cells']if z in cs[i]];b._require(canonical(e.get('branchCoverage'))==canonical({'kind':'first-group-Z-places-or-none','placements':places,'noneAssumption':places}),'Every first-group place and its no-number case required')
 cells=set().union(*(set(q['cells'])for q in e['pattern']['groups']));frames=b._cell_frames(cells)|{b._frame(q['unit'],q['unitIndex'])for q in e['pattern']['groups']};b._appearance(e['frames'],frames,4,'All four chain groups');b._appearance(e['labels'],b._labels(cs,cells),3,'All actual chain notes');return g,cs

def expected_checkpoint(e,name,*,base):
 b=base;g=list(map(int,e['grid']));count=len(e['trials']);final=name=='final';done=count if final else 0 if name=='initial'else int(name.split('-')[1]);removed={tuple(q)for step in e['startingCleanup']for q in step['eliminations']};boards=[]
 for k in range(done+1):
  filled=g.copy();excluded=set(removed)
  if k:
   for event in e['trials'][k-1]['events']:
    i,d=event['choice']
    if event['op']=='guess':filled[i]=d
    else:excluded.add((i,d))
  elif final:excluded.update(map(tuple,e['targets']))
  cs={i:{d for d in ds if(i,d)not in excluded}for i,ds in b._candidates(filled).items()};b._consistent(filled,cs);singles=len(b._forced(filled,cs))
  boards.append({'slot':k,'host':None,'overlays':[],'fills':[d-1 for d in filled],'notes':[(i,d)not in excluded for i in range(81)for d in range(1,10)],'fixes':[bool(d)for d in g],'valid':True,'singles':singles,'status':'definite'if singles else'dilemma','warnings':{key:0 for key in ['starving','crowded','uniqueness','conflict','warningCells','conflictGroups']},'crowdedConstraints':[],'starvingConstraints':[],'uniquenessGroups':[]})
 return {'boards':boards,'boardCount':done+1,'canUndo':bool(e['startingCleanup'])or name!='initial','canRedo':False,'redo':None,'displaySlot':0 if name in ['initial','final']else done}

def validate_checkpoints(e,*,base):
 names=['initial',*[f'copy-{k}-result'for k in range(1,len(e['trials'])+1)],'final'];actual=e.get('coreCheckpoints');base._require(type(actual)is dict and set(actual)==set(names),'Every full-state Core checkpoint required')
 for name in names:base._require(canonical(actual[name])==canonical(expected_checkpoint(e,name,base=base)),'Wrong fills, notes, history, selection or any warning in '+name)
