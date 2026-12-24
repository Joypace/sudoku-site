"""A separate two-answer illustration, followed by real unique BUG+1 positions."""
from itertools import product

def illustration(e, *, base):
 b=base;b._require(e.get('kind')=='different-puzzle-pure-bug-pairing-illustration','Explicit DIFFERENT teaching-puzzle role required')
 text=e['grid'];b._require(type(text)is str and len(text)==81 and all(q in '0123456789'for q in text),'Exact teaching givens required');g=list(map(int,text));cs=b._candidates(g);b._consistent(g,cs)
 b._require(4<=len(cs)<=12 and all(len(ds)==2 for ds in cs.values()),'Small complete two-note illustration required')
 b._require(not b._forced(g,cs),'The teaching puzzle must not start with forced moves')
 for u in b.UNITS:
  for d in b.DIGITS-{g[i]for i in u}:b._require(len(b._live(cs,u,d))==2,'Each missing digit must have exactly two places in every unit')
 answers=[];cells=sorted(cs)
 for values in product(*(sorted(cs[i])for i in cells)):
  filled=g.copy()
  for i,d in zip(cells,values):filled[i]=d
  if all({filled[i]for i in u}==b.DIGITS for u in b.UNITS):answers.append(''.join(map(str,filled)))
 b._require(len(answers)==2 and sorted(e['completions'])==sorted(answers),'The DIFFERENT teaching puzzle must have exactly two real answers')
 b._require(all({int(s[i])for s in answers}==cs[i]for i in cs),'The two answers must exchange both notes in every empty cell')
 copies=e['copies'];b._require(type(copies)is list and len(copies)==2,'Show both answers on two actual copied boards')
 starts=[];reached=[]
 for branch in copies:
  state=g.copy();notes={i:set(ds)for i,ds in cs.items()};b._require(type(branch)is list and len(branch)==len(cs),'Each teaching copy must visibly fill every empty cell')
  for k,raw in enumerate(branch):
   i,d=b._choice(raw);b._require(d in notes.get(i,()),'Teaching fill must be available')
   if k:b._require((i,d)in b._forced(state,notes),'Only the first teaching fill is a guess')
   else:starts.append((i,d))
   state[i]=d;notes=b._candidates(state);b._consistent(state,notes)
  reached.append(''.join(map(str,state)))
 b._require(starts[0][0]==starts[1][0]and{q[1]for q in starts}==cs[starts[0][0]],'The illustration tries both notes of the same cell')
 b._require(sorted(reached)==sorted(answers),'Both actual completions must be shown')
 return {'answers':answers,'cells':cells,'notes':{str(i):sorted(ds)for i,ds in cs.items()}}

def real_position(e, *, base, bug, unique_root):
 """Global pair-count reason, with a single odd-note demonstration copy."""
 b=base;b._require(e.get('slug')=='bug-plus-one'and e.get('ideaVersion')==1,'BUG+1 idea profile required');unique_root(e['grid']);g=list(map(int,e['grid']));cs=b._candidates(g);b._consistent(g,cs);b._require(not b._forced(g,cs),'Real BUG+1 must have no singles');p=e['pattern'];targets,frames,labels=bug._bug(p,g,cs)
 b._require(set(map(tuple,e['targets']))==targets and len(e['targets'])==len(targets),'Exactly the residual pair must be removed')
 b._appearance(e['frames'],frames,4,'BUG reveal frames');b._appearance(e['labels'],labels,3,'BUG reveal labels')
 b._require(e['demonstration']=={'firstFill':[p['cell'],p['digit']]},'Return to the real puzzle and demonstrate the odd note, without substitute failed-value trials')
 return {'oddCell':p['cell'],'oddDigit':p['digit'],'pair':sorted(cs[p['cell']]-{p['digit']}),'remainingCells':sorted(cs)}
