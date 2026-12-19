"""Reject advanced examples with the same advertised elimination available earlier.

X-Wing checks eleven preceding basic methods. Skyscraper admission enumerates
all twelve preceding course methods and their
repeated deductions. Kite additionally checks every Skyscraper deduction;
XY-Wing also checks every Kite deduction. It never guesses or uses a solution
oracle, and it never resets earlier
candidate removals. Unrelated easy moves are not a rejection. Other advanced
profiles require their own explicit coverage; this module does not certify them.
"""
from itertools import combinations, permutations
from pathlib import Path
import importlib.util
import re
_spec=importlib.util.spec_from_file_location('suitability_ordinary_basis',Path(__file__).with_name('intermediate_proofs.py'))
_basis=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_basis)
UNITS,PEERS,DIGITS=_basis.UNITS,_basis.PEERS,_basis.DIGITS
_candidates,_consistent=_basis._candidates,_basis._consistent

# The Skyscraper, Kite and XY-Wing policies declare their complete prerequisite sets.
# Other scores are used by source-audit callers, not a claim of global ranking.
RANK={'full-house':0,'naked-single':1,'hidden-single':2,
      'pointing':3,'claiming':3,'naked-pair':4,'locked-pair':4,'hidden-pair':4,
      'naked-triple':5,'locked-triple':5,'hidden-triple':5,'x-wing':6,
      'skyscraper':7,'two-string-kite':7,'xy-wing':7,
      'swordfish':8,'xyz-wing':8,'w-wing':8,'empty-rectangle':8,'turbot-fish':8,
      'naked-quadruple':8,'hidden-quadruple':8,'jellyfish':9}

def witness(name,unit,cells,digits,targets,**extra):
 return {'technique':name,'unit':unit,'cells':sorted(cells),'digits':sorted(digits),'eliminations':[list(q)for q in sorted(targets)],**extra}

def deductions(grid,cs,max_rank):
 # A placement is additionally a proof of all peer/same-cell exclusions.
 singles=[]
 for u,unit in enumerate(UNITS):
  blank=[i for i in unit if not grid[i]]
  if len(blank)==1:
   i=blank[0];d=next(iter(DIGITS-set(grid[j]for j in unit)))
   singles.append((0,'full-house',u,i,d))
 for i,ds in cs.items():
  if len(ds)==1:singles.append((1,'naked-single',None,i,next(iter(ds))))
 for u,unit in enumerate(UNITS):
  for d in DIGITS:
   places=[i for i in unit if d in cs.get(i,())]
   if len(places)==1:singles.append((2,'hidden-single',u,places[0],d))
 for rank,name,u,i,d in sorted(set(singles),key=lambda x:(x[0],x[3],x[4],str(x[2]))):
  if rank>=max_rank:continue
  targets={(i,x)for x in cs[i]-{d}}|{(j,d)for j in PEERS[i]if d in cs.get(j,())}
  yield witness(name,u,[i],[d],targets,placement=[i,d])
 if 3<max_rank:
  for box in range(18,27):
   for d in DIGITS:
    cells={i for i in UNITS[box]if d in cs.get(i,())}
    if len(cells)<2:continue
    for off,axis in [(0,lambda i:i//9),(9,lambda i:i%9)]:
     values={axis(i)for i in cells}
     if len(values)==1:
      line=off+next(iter(values));targets={(j,d)for j in UNITS[line]-UNITS[box]if d in cs.get(j,())}
      if targets:yield witness('pointing',box,cells,[d],targets,otherUnit=line)
  for line in range(18):
   for d in DIGITS:
    cells={i for i in UNITS[line]if d in cs.get(i,())}
    boxes={(i//27)*3+(i%9)//3 for i in cells}
    if len(cells)>=2 and len(boxes)==1:
     box=18+next(iter(boxes));targets={(j,d)for j in UNITS[box]-UNITS[line]if d in cs.get(j,())}
     if targets:yield witness('claiming',line,cells,[d],targets,otherUnit=box)
 for n,rank in [(2,4),(3,5),(4,8)]:
  if rank>=max_rank:continue
  for u,unit in enumerate(UNITS):
   cells=[i for i in sorted(unit)if 1<len(cs.get(i,()))<=n]
   for chosen in combinations(cells,n):
    ds=set().union(*(cs[i]for i in chosen))
    if len(ds)==n:
     targets={(j,d)for j in unit-set(chosen)for d in ds&cs.get(j,set())}
     if targets:yield witness(f'naked-{ {2:"pair",3:"triple",4:"quadruple"}[n]}',u,chosen,ds,targets)
   live={d:{i for i in unit if d in cs.get(i,())}for d in DIGITS}
   for ds in combinations([d for d in sorted(DIGITS)if 1<len(live[d])<=n],n):
    chosen=set().union(*(live[d]for d in ds))
    if len(chosen)==n:
     targets={(i,d)for i in chosen for d in cs[i]-set(ds)}
     if targets:yield witness(f'hidden-{ {2:"pair",3:"triple",4:"quadruple"}[n]}',u,chosen,ds,targets)
 for n,rank in [(2,6),(3,8),(4,9)]:
  if rank>=max_rank:continue
  for transpose in [False,True]:
   for d in DIGITS:
    bases={r:{(i//9 if transpose else i%9)for i in UNITS[r+9*transpose]if d in cs.get(i,())}for r in range(9)}
    for selected in combinations([r for r in range(9)if 2<=len(bases[r])<=n],n):
     covers=set().union(*(bases[r]for r in selected))
     if len(covers)!=n:continue
     cells={((c*9+r)if transpose else(r*9+c))for r in selected for c in bases[r]}
     targets={(i,d)for i in cs if d in cs[i]and(i//9 if transpose else i%9)in covers and(i%9 if transpose else i//9)not in selected}
     if targets:yield witness({2:'x-wing',3:'swordfish',4:'jellyfish'}[n],None,cells,[d],targets,baseUnits=list(selected),coverUnits=sorted(covers),orientation='columns'if transpose else'rows')

SKYSCRAPER_SIMPLER_RULES=('full-house','naked-single','hidden-single','naked-pair','locked-pair','pointing','claiming','hidden-pair','naked-triple','locked-triple','hidden-triple','x-wing')

class SimplerTechniqueFound(ValueError):
 def __init__(self,witness):
  self.witness=witness;super().__init__('Advertised target has simpler '+witness['technique']+' deduction')

def observed_witness(grid,cs,w):
 cells=set(w['cells'])|{i for i,d in w['eliminations']}
 for u in [w.get('unit'),w.get('otherUnit')]:
  if u is not None:cells.update(UNITS[u])
 for u in w.get('strongUnits',[]):cells.update(UNITS[u])
 if'baseUnits'in w:
  off=9 if w['orientation']=='columns'else 0
  for n in w['baseUnits']:cells.update(UNITS[off+n])
  for n in w['coverUnits']:cells.update(UNITS[9-off+n])
 return {**w,'premises':{'fills':{str(i):grid[i]for i in sorted(cells)},'candidates':{str(i):sorted(cs.get(i,()))for i in sorted(cells)}}}

def apply_deduction(grid,cs,w):
 if'placement'in w:
  i,d=w['placement'];grid[i]=d;del cs[i]
 for i,d in w['eliminations']:
  if i in cs:cs[i].discard(d)
 _consistent(grid,cs)

def _closure(text,generate):
 grid=list(map(int,text));cs={i:set(ds)for i,ds in _candidates(grid).items()};_consistent(grid,cs);steps=[];removed=set()
 for _ in range(729):
  choices=list(generate(grid,cs))
  if not choices:return grid,cs,steps,removed
  choices.sort(key=lambda w:(RANK[w['technique']],w['technique'],str(w['unit']),w['cells'],w['digits']))
  w=choices[0];steps.append(observed_witness(grid,cs,w));removed.update(map(tuple,w['eliminations']));apply_deduction(grid,cs,w)
 raise ValueError('Simpler closure bound exhausted; no suitability pass')

def simpler_closure(text,max_rank):
 return _closure(text,lambda grid,cs:deductions(grid,cs,max_rank))

def _require_suitable(example,rules,scope,generate):
 text=example.get('grid');raw=example.get('targets')
 if type(text)is not str or re.fullmatch('[0-9]{81}',text)is None:raise ValueError('Exact original 81-cell grid required')
 if type(raw)is not list or not raw:raise ValueError('Elimination targets required')
 if any(type(q)is not list or len(q)!=2 or type(q[0])is not int or type(q[1])is not int or not 0<=q[0]<81 or not 1<=q[1]<=9 for q in raw):raise ValueError('Typed original targets required')
 targets={tuple(q)for q in raw}
 if len(targets)!=len(raw):raise ValueError('Duplicate original target')
 grid=list(map(int,text));cs={i:set(ds)for i,ds in _candidates(grid).items()};_consistent(grid,cs)
 if any(d not in cs.get(i,())for i,d in targets):raise ValueError('Advertised target must initially be available')
 for w in generate(grid,cs):
  overlap=targets&set(map(tuple,w['eliminations']))
  if overlap:raise SimplerTechniqueFound({**observed_witness(grid,cs,w),'matchingTargets':[list(q)for q in sorted(overlap)],'phase':'initial'})
 _,_,steps,removed=_closure(text,generate)
 if targets&removed:
  w=next(w for w in steps if targets&set(map(tuple,w['eliminations'])))
  raise SimplerTechniqueFound({**w,'matchingTargets':[list(q)for q in sorted(targets&set(map(tuple,w['eliminations'])))],'phase':'simpler-only-closure','precedingSteps':steps[:steps.index(w)]})
 return {'policy':'no-simpler-same-target-v1','scope':scope,'checkedRules':list(rules),'fixedPoint':True,'steps':steps,'targetCount':len(targets),'noTargetTrimming':True}

def require_skyscraper_suitable(example):
 return _require_suitable(example,SKYSCRAPER_SIMPLER_RULES,'Skyscraper: all twelve earlier course methods, including locked subset variants, both fish orientations and repeated simpler-only deductions',lambda grid,cs:deductions(grid,cs,7))

def targets_for(e):
 raw=e.get('targets',[])
 return {tuple(q)if isinstance(q,list)else(q,e['digit'])for q in raw}



NAKED_PAIR_SIMPLER_RULES=('full-house','naked-single','hidden-single','pointing','claiming')

def require_naked_pair_suitable(example):
 return _require_suitable(example,NAKED_PAIR_SIMPLER_RULES,'Naked Pair: singles and locked candidates, including repeated deductions',lambda grid,cs:deductions(grid,cs,4))

def require_locked_pair_suitable(example):
 return _require_suitable(example,NAKED_PAIR_SIMPLER_RULES,'Locked Pair: singles and locked candidates in either house, including repeated deductions',lambda grid,cs:deductions(grid,cs,4))


HIDDEN_PAIR_SIMPLER_RULES=('full-house','naked-single','hidden-single','naked-pair','locked-pair','pointing','claiming')

def hidden_pair_simpler_deductions(grid,cs):
 # Locked Pair is the union of its two house-specific Naked Pair deductions.
 # Exclude Hidden Pair itself; it must not reject its own teaching examples.
 yield from (w for w in deductions(grid,cs,5)if w['technique']!='hidden-pair')

def require_hidden_pair_suitable(example):
 return _require_suitable(example,HIDDEN_PAIR_SIMPLER_RULES,'Hidden Pair: all seven preceding course methods, including repeated deductions',hidden_pair_simpler_deductions)

NAKED_TRIPLE_SIMPLER_RULES=(*HIDDEN_PAIR_SIMPLER_RULES,'hidden-pair')

def require_naked_triple_suitable(example):
 return _require_suitable(example,NAKED_TRIPLE_SIMPLER_RULES,'Naked Triple: all eight preceding single, locked-candidate and pair methods plus repeated closure',lambda grid,cs:deductions(grid,cs,5))


def require_locked_triple_suitable(example):
 # A Locked Triple combines the same three-cell subset across its line and box.
 # House-specific Naked Triples are the same technique, not a lower-level rule.
 return _require_suitable(example,NAKED_TRIPLE_SIMPLER_RULES,'Locked Triple: all eight preceding single, locked-candidate and pair methods in both houses plus repeated closure',lambda grid,cs:deductions(grid,cs,5))


def require_hidden_triple_suitable(example):
 return _require_suitable(example,NAKED_TRIPLE_SIMPLER_RULES,'Hidden Triple: all eight preceding single, locked-candidate and pair methods plus repeated closure',lambda grid,cs:deductions(grid,cs,5))


X_WING_SIMPLER_RULES=tuple(name for name in SKYSCRAPER_SIMPLER_RULES if name!='x-wing')

def require_x_wing_suitable(example):
 # The original X-Wing certificate uses flat target cells and one shared digit.
 # Normalize a comparison copy only; preserve the full original certificate.
 digit=example.get('digit');cells=example.get('targets')
 if type(digit)is not int or not 1<=digit<=9:raise ValueError('Typed X-Wing digit required')
 if type(cells)is not list or any(type(i)is not int or not 0<=i<81 for i in cells):raise ValueError('Typed X-Wing target cells required')
 compared={**example,'targets':[[i,digit]for i in cells]}
 return _require_suitable(compared,X_WING_SIMPLER_RULES,'X-Wing: all eleven preceding basic methods and their repeated deductions',lambda grid,cs:deductions(grid,cs,6))


KITE_SIMPLER_RULES=SKYSCRAPER_SIMPLER_RULES+('skyscraper',)

def skyscraper_deductions(grid,cs):
 """Every complete parallel conjugate-pair pattern; no presentation filters."""
 seen=set()
 for columns in [False,True]:
  for digit in sorted(DIGITS):
   links=[(n,[i for i in sorted(UNITS[n+9*columns])if digit in cs.get(i,())])for n in range(9)]
   for (u,left),(v,right)in combinations([(u,cells)for u,cells in links if len(cells)==2],2):
    for (a,b),(c,f)in ((x,y)for x in permutations(left)for y in permutations(right)):
     cross=lambda i:i//9 if columns else i%9
     if cross(a)!=cross(c)or cross(b)==cross(f):continue
     pattern={'digit':digit,'orientation':'columns'if columns else'rows','links':[[a,b],[c,f]]}
     targets,frames,labels=_basis._two_links('skyscraper',pattern,cs)
     if not targets:continue
     key=(digit,tuple(sorted(targets)),tuple(sorted([a,b,c,f])))
     if key in seen:continue
     seen.add(key)
     yield witness('skyscraper',None,[a,b,c,f],[digit],targets,pattern=pattern,strongUnits=[u+9*columns,v+9*columns])

def kite_simpler_deductions(grid,cs):
 yield from deductions(grid,cs,7)
 yield from skyscraper_deductions(grid,cs)

def kite_simpler_closure(text):
 return _closure(text,kite_simpler_deductions)

def require_kite_suitable(example):
 return _require_suitable(example,KITE_SIMPLER_RULES,'Two-String Kite: twelve preceding basic/fish methods plus exhaustive Skyscraper and their repeated deductions',kite_simpler_deductions)

def kite_deductions(grid,cs):
 """All complete row/column conjugate links with distinct inner box ends."""
 seen=set()
 for digit in sorted(DIGITS):
  rows=[(n,[i for i in sorted(UNITS[n])if digit in cs.get(i,())])for n in range(9)]
  cols=[(n,[i for i in sorted(UNITS[9+n])if digit in cs.get(i,())])for n in range(9)]
  for r,row in rows:
   if len(row)!=2:continue
   for col,column in cols:
    if len(column)!=2:continue
    for (a,b),(c,f)in ((x,y)for x in permutations(row)for y in permutations(column)):
     if len({a,b,c,f})!=4 or (a//27,a%9//3)!=(c//27,c%9//3):continue
     pattern={'digit':digit,'links':[[a,b],[c,f]]}
     targets,_,_=_basis._two_links('two-string-kite',pattern,cs)
     key=(digit,tuple(sorted(targets)),tuple(sorted([a,b,c,f])))
     if not targets or key in seen:continue
     seen.add(key)
     yield witness('two-string-kite',None,[a,b,c,f],[digit],targets,pattern=pattern,strongUnits=[r,9+col])

XY_WING_SIMPLER_RULES=KITE_SIMPLER_RULES+('two-string-kite',)

def xy_wing_simpler_deductions(grid,cs):
 yield from kite_simpler_deductions(grid,cs)
 yield from kite_deductions(grid,cs)

def require_xy_wing_suitable(example):
 return _require_suitable(example,XY_WING_SIMPLER_RULES,'XY-Wing: twelve preceding basic/fish methods plus exhaustive Skyscraper and Two-String Kite and their repeated deductions',xy_wing_simpler_deductions)

def xy_wing_deductions(grid,cs):
 """All bivalue pivots/peer wings, including valid degenerate visibility."""
 for pivot in sorted(cs):
  if len(cs[pivot])!=2:continue
  wings=sorted(i for i in PEERS[pivot]if len(cs.get(i,()))==2)
  for a,b in combinations(wings,2):
   for digit in sorted(cs[a]&cs[b]):
    if digit in cs[pivot]:continue
    if {frozenset(cs[a]-{digit}),frozenset(cs[b]-{digit})}!={frozenset({v})for v in cs[pivot]}:continue
    pattern={'pivot':pivot,'wings':[a,b],'digits':sorted(cs[pivot]),'digit':digit}
    targets,_,_=_basis._wings('xy-wing',pattern,cs)
    if targets:yield witness('xy-wing',None,[pivot,a,b],cs[pivot]|{digit},targets,pattern=pattern)

SWORDFISH_SIMPLER_RULES=XY_WING_SIMPLER_RULES+('xy-wing','naked-quadruple','hidden-quadruple')

def swordfish_simpler_deductions(grid,cs):
 yield from xy_wing_simpler_deductions(grid,cs)
 yield from xy_wing_deductions(grid,cs)
 yield from (w for w in deductions(grid,cs,9)if w['technique']in ('naked-quadruple','hidden-quadruple'))

def require_swordfish_suitable(example):
 return _require_suitable(example,SWORDFISH_SIMPLER_RULES,'Swordfish: earlier basic/fish/link/XY-Wing methods plus all local quadruples, and their repeated deductions',swordfish_simpler_deductions)

XYZ_WING_SIMPLER_RULES=SWORDFISH_SIMPLER_RULES+('swordfish',)

def xyz_wing_simpler_deductions(grid,cs):
 yield from swordfish_simpler_deductions(grid,cs)
 yield from (w for w in deductions(grid,cs,9)if w['technique']=='swordfish')

def require_xyz_wing_suitable(example):
 return _require_suitable(example,XYZ_WING_SIMPLER_RULES,'XYZ-Wing: preceding basic, fish, link and XY-Wing methods plus local quadruples and their repeated deductions',xyz_wing_simpler_deductions)

def xyz_wing_deductions(grid,cs):
 """Every complete three-note pivot and corresponding two bivalue wings."""
 for pivot in sorted(cs):
  if len(cs[pivot])!=3:continue
  wings=sorted(i for i in PEERS[pivot]if len(cs.get(i,()))==2 and cs[i]<cs[pivot])
  for a,b in combinations(wings,2):
   common=cs[a]&cs[b]
   if len(common)!=1 or cs[a]|cs[b]!=cs[pivot]:continue
   digit=next(iter(common));pattern={'pivot':pivot,'wings':[a,b],'digits':sorted(cs[pivot]),'digit':digit}
   targets,_,_=_basis._wings('xyz-wing',pattern,cs)
   if targets:yield witness('xyz-wing',None,[pivot,a,b],cs[pivot],targets,pattern=pattern)

W_WING_SIMPLER_RULES=XYZ_WING_SIMPLER_RULES+('xyz-wing',)

def w_wing_simpler_deductions(grid,cs):
 yield from xyz_wing_simpler_deductions(grid,cs)
 yield from xyz_wing_deductions(grid,cs)

def require_w_wing_suitable(example):
 return _require_suitable(example,W_WING_SIMPLER_RULES,'W-Wing: all nineteen preceding basic, fish, link and wing methods plus local quadruples and their repeated deductions',w_wing_simpler_deductions)

def w_wing_deductions(grid,cs):
 pairs={}
 for i in sorted(cs):
  if len(cs[i])==2:pairs.setdefault(tuple(sorted(cs[i])),[]).append(i)
 for digits,cells in pairs.items():
  for a,b in combinations(cells,2):
   if b in PEERS[a]:continue
   for x,y in [digits,digits[::-1]]:
    for u,unit in enumerate(UNITS):
     link=sorted(i for i in unit if x in cs.get(i,()))
     if len(link)!=2 or set(link)&{a,b}:continue
     for ends in [link,link[::-1]]:
      if ends[0]not in PEERS[a]or ends[1]not in PEERS[b]:continue
      p={'cells':[a,b],'digits':[x,y],'link':ends,'unit':['row','column','box'][u//9],'unitIndex':u%9}
      targets,_,_=_basis._w_wing(p,cs)
      if targets:yield witness('w-wing',u,[a,b,*ends],[x,y],targets,pattern=p)

EMPTY_RECTANGLE_SIMPLER_RULES=W_WING_SIMPLER_RULES+('w-wing',)

def empty_rectangle_simpler_deductions(grid,cs):
 yield from w_wing_simpler_deductions(grid,cs)
 yield from w_wing_deductions(grid,cs)

def require_empty_rectangle_suitable(example):
 return _require_suitable(example,EMPTY_RECTANGLE_SIMPLER_RULES,'Empty Rectangle: all twenty earlier methods and their repeated deductions',empty_rectangle_simpler_deductions)


def require_pointing_suitable(example):
 digit=example.get('digit');cells=example.get('targets')
 if type(digit)is not int or not 1<=digit<=9:raise ValueError('Typed Pointing digit required')
 if type(cells)is not list or any(type(i)is not int or not 0<=i<81 for i in cells):raise ValueError('Typed Pointing target cells required')
 return _require_suitable({**example,'targets':[[i,digit]for i in cells]},('full-house','naked-single','hidden-single'),'Pointing: strictly simpler singles and repeated closure',lambda grid,cs:deductions(grid,cs,3))

def require_claiming_suitable(example):
 digit=example.get('digit');cells=example.get('targets')
 if type(digit)is not int or not 1<=digit<=9:raise ValueError('Typed Claiming digit required')
 if type(cells)is not list or any(type(i)is not int or not 0<=i<81 for i in cells):raise ValueError('Typed Claiming target cells required')
 return _require_suitable({**example,'targets':[[i,digit]for i in cells]},('full-house','naked-single','hidden-single'),'Claiming: strictly simpler singles and repeated closure',lambda grid,cs:deductions(grid,cs,3))


def empty_rectangle_deductions(grid,cs):
 for box in range(9):
  unit=UNITS[18+box]
  for digit in range(1,10):
   live={i for i in unit if digit in cs.get(i,())}
   if not 3<=len(live)<=4:continue
   for r in range(box//3*3,box//3*3+3):
    for c in range(box%3*3,box%3*3+3):
     if r*9+c in live:continue
     ra={i for i in live if i//9==r};ca={i for i in live if i%9==c}
     if not ra or not ca or ra|ca!=live:continue
     for kind in ['row','column']:
      for n in range(9):
       a=n*9+c if kind=='row'else r*9+n
       if a in unit or digit not in cs.get(a,()):continue
       link=sorted(i for i in UNITS[n+(9 if kind=='column'else 0)]if digit in cs.get(i,()))
       if len(link)!=2 or a not in link:continue
       b=next(i for i in link if i!=a)
       if b in unit:continue
       p={'boxIndex':box,'row':r,'col':c,'link':[a,b],'unit':kind,'unitIndex':n,'digit':digit}
       targets,_,_=_basis._empty_rectangle(p,cs)
       if targets:yield witness('empty-rectangle',18+box,[*live,a,b],[digit],targets,pattern=p)

TURBOT_SIMPLER_RULES=EMPTY_RECTANGLE_SIMPLER_RULES+('empty-rectangle',)
def turbot_simpler_deductions(grid,cs):
 yield from empty_rectangle_simpler_deductions(grid,cs)
 yield from empty_rectangle_deductions(grid,cs)
def require_turbot_suitable(example):
 return _require_suitable(example,TURBOT_SIMPLER_RULES,'Turbot Fish: all twenty-one preceding methods and repeated closure',turbot_simpler_deductions)


def rectangle_simpler_deductions(grid,cs):
 yield from deductions(grid,cs,10)
 for fn in (skyscraper_deductions,kite_deductions,xy_wing_deductions,xyz_wing_deductions,w_wing_deductions,empty_rectangle_deductions):yield from fn(grid,cs)

def require_rectangle_suitable(example,label):
 rules=(*EMPTY_RECTANGLE_SIMPLER_RULES,'empty-rectangle','jellyfish')
 return _require_suitable(example,rules,label+' ordinary prerequisites: intersections, subsets through four, fish through Jellyfish, Skyscraper, Kite, XY/XYZ/W-Wing and Empty Rectangle, including repeated deductions',rectangle_simpler_deductions)
