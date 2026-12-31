"""Every central choice locks its corresponding group and excludes the outside note."""
import json,re
canonical=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)

def derive(p,cs,*,base,quality):
 b=base;b._require(type(p)is dict and set(p)=={'kind','stem','petals','z'}and p['kind']=='death-blossom','Exact stem and petals required');stem=b._integer(p['stem'],81,'stem cell');z=b._integer(p['z'],10,'common petal number',1);b._require(stem in cs and 3<=len(cs[stem])<=4 and z not in cs[stem],'A real three/four-note stem, with a different petal number');petals=p['petals'];b._require(type(petals)is list and len(petals)==len(cs[stem])and[q['link']for q in petals]==sorted(cs[stem]),'One petal for EVERY actual stem note');inside={stem};all_places=set()
 for q in petals:
  b._require(type(q)is dict and set(q)=={'link','group'},'Exact petal/link fields');g=q['group'];b._require(type(g)is dict and set(g)=={'unit','unitIndex','cells','digits'},'Exact almost locked petal required');cells=b._cells(g['cells']);ds=b._digits(g['digits'],len(cells)+1)
  b._require(cells==sorted(cells)and 1<=len(cells)<=4 and set(cells)<=b._unit(g)and all(i in cs for i in cells)and stem not in cells,'One to four petal cells in one unit, outside the stem');b._require(ds==set().union(*(cs[i]for i in cells))and quality.matching(cells,cs),'A petal has one extra number and a legal assignment');link=q['link'];b._require(link in ds and z in ds and all(i in b.PEERS[stem]for i in cells if link in cs[i]),'The stem sees every linking place, and every petal has the common number');inside.update(cells);all_places.update(i for i in cells if z in cs[i])
 b._require(any(len(q['group']['cells'])>1 for q in petals),'Use at least one multi-cell almost locked group');b._require(len({tuple(q['group']['cells'])for q in petals})==len(petals),'Use distinct petals, with overlap allowed');targets={(i,z)for i in cs if i not in inside and z in cs[i]and all(i in b.PEERS[j]for j in all_places)};b._require(targets,'All petal places must see a real outside target');return targets

def trials(grid,cs,p,*,base,quality,warning):
 b=base;targets=derive(p,cs,base=b,quality=quality);stem=p['stem'];z=p['z'];allowed=lambda i,d:d!=5 and not(i%9==0 and d in(1,4,7))and not(i%9==8 and d in(3,6,9));b._require(1<=len(targets)<=4 and all(allowed(i,d)for i,d in targets)and all(allowed(stem,d)for d in cs[stem]),'Every copy and target must fit supported gestures');out=[]
 for petal in p['petals']:
  d=petal['link'];g=grid.copy();g[stem]=d;now={i:set(v)&cs[i]for i,v in b._candidates(g).items()};group=petal['group'];cells=group['cells'];union=set().union(*(now[i]for i in cells));b._require(union==set(group['digits'])-{d}and len(union)==len(cells)and quality.matching(cells,now),'The selected petal must actually lock');events=[{'op':'guess','choice':[stem,d]}]
  def clean():
   w=warning(g,now,base=b);b._require(not w['starving']and not w['crowded'],'A petal test must not introduce an unrelated warning')
  clean()
  for i,x in sorted(targets):
   b._require(x in now.get(i,())and all(i in b.PEERS[j]for j in cells if x in now[j]),'This removal follows only the chosen petal');now[i].remove(x);events.append({'op':'strike','choice':[i,x]});clean()
  out.append({'assumption':[stem,d],'petalLink':d,'events':events,'lockedDigits':sorted(union),'remainingNotes':{str(i):sorted(v)for i,v in now.items()}})
 return out

def validate(e,*,base,quality,prior,starting,four,warning,unique_root):
 b=base;b._require(type(e)is dict and e.get('slug')=='death-blossom'and type(e.get('grid'))is str and re.fullmatch('[0-9]{81}',e['grid']),'Exact Death Blossom namespace and grid required');unique_root(e['grid']);g,cs=starting.position(e,base=b,quality=quality,prior=prior,four=four)
 targets=derive(e['pattern'],cs,base=b,quality=quality);b._require(canonical(e.get('targets'))==canonical([list(q)for q in sorted(targets)]),'Keep the full target set that sees every common-number place in every petal');planned=trials(g,cs,e['pattern'],base=b,quality=quality,warning=warning);b._require(canonical(e.get('trials'))==canonical(planned),'Every central option needs exactly its matching locked group and proved outside strikes')
 stem=e['pattern']['stem'];choices=[[stem,d]for d in sorted(cs[stem])];b._require(canonical(e.get('branchCoverage'))==canonical({'kind':'every-central-note-locks-its-group','cell':stem,'choices':choices}),'Copies must exhaust all actual central notes')
 groups=[q['group']for q in e['pattern']['petals']];cells={stem}|set().union(*(set(q['cells'])for q in groups));frames=b._cell_frames(cells)|{b._frame(q['unit'],q['unitIndex'])for q in groups};b._appearance(e['frames'],frames,4,'Every petal and the central cell');b._appearance(e['labels'],b._labels(cs,cells),3,'Every actual central and petal note');return g,cs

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
