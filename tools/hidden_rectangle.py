"""Hidden Rectangle: one pair-only corner, three expanded corners, two strong units."""
import re

def derive(p,cs,*,base,rectangle):
 b=base
 b._require(type(p)is dict and set(p)=={'kind','rows','columns','boxes','corners','pairCell','opposite','digits','strongDigit','eliminatedDigit'},'Exact Hidden Rectangle premise fields required')
 b._require(p['kind']=='hidden-rectangle','Hidden Rectangle required')
 rows=rectangle._indices(p['rows'],2,'rectangle rows');cols=rectangle._indices(p['columns'],2,'rectangle columns');corners=[r*9+c for r in rows for c in cols]
 b._require(b._cells(p['corners'],4)==corners and all(i in cs for i in corners),'All four corners must be originally blank')
 boxes=sorted({i//27*3+i%9//3 for i in corners});b._require(len(boxes)==2 and rectangle._indices(p['boxes'],2,'rectangle boxes')==boxes,'Exactly two boxes required')
 pair=b._digits(p['digits'],2);a=b._integer(p['pairCell'],81,'pair-only corner');d=b._integer(p['opposite'],81,'opposite corner')
 b._require(a in corners and d in corners and a//9!=d//9 and a%9!=d%9,'Opposite corners required')
 b._require(cs[a]==pair and all(pair<cs[i]for i in corners if i!=a),'Exactly one pair-only corner and three expanded corners required; do not relabel another UR type')
 dr,dc=divmod(d,9);other=[a//9*9+dc,dr*9+a%9]
 strong=[x for x in sorted(pair)if b._live(cs,b.UNITS[dr],x)=={d,other[1]}and b._live(cs,b.UNITS[9+dc],x)=={d,other[0]}]
 b._require(len(strong)==1 and b._digits([p['strongDigit']],1)==set(strong),'Declare the actual digit confined to BOTH opposite-corner units')
 x=strong[0];y=next(iter(pair-{x}));b._require(b._digits([p['eliminatedDigit']],1)=={y},'Exclude the other pair digit at the opposite corner')
 frames=b._cell_frames(corners)|{(dr,0,1,9),(0,dc,9,1)};marks={a:pair,d:pair,other[0]:{x},other[1]:{x}}
 return {(d,y)},frames,b._labels(marks,corners)

def validate(e,*,base,rectangle,unique_root):
 b=base
 try:
  b._require(type(e)is dict and e.get('slug','hidden-rectangle')=='hidden-rectangle','Wrong Hidden Rectangle namespace')
  text=e['grid'];b._require(type(text)is str and re.fullmatch('[0-9]{81}',text),'Exact starting grid required');grid=list(map(int,text));cs=b._candidates(grid);b._consistent(grid,cs);b._require(not b._forced(grid,cs),'Initial position must have zero singles')
  premise=e['uniquenessPremise'];b._require(type(premise)is dict and set(premise)=={'kind','solutionCount'}and premise['kind']=='unique-root'and type(premise['solutionCount'])is int and premise['solutionCount']==1,'Explicit unique-root premise required');unique_root(text)
  targets,frames,labels=derive(e['pattern'],cs,base=b,rectangle=rectangle);claimed=[b._choice(q)for q in e['targets']];b._require(len(claimed)==len(set(claimed))and set(claimed)==targets,'Keep the exact Hidden Rectangle elimination')
  b._appearance(e['frames'],frames,4,'Hidden Rectangle frames');b._appearance(e['labels'],labels,3,'Hidden Rectangle labels');rectangle.refutations(e,grid,cs,targets,base=b)
 except(KeyError,TypeError,IndexError,AttributeError)as ex:raise ValueError('Malformed Hidden Rectangle example')from ex

def validate_story(data,e,*,base,common,rectangle_stories):
 rectangle_stories.validate_refutation_story(data,e,common,base)
