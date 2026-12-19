"""UR6: diagonal expanded corners and the pair digit confined to four units.

Every advertised note gets a separate rejected copy; no roof-is-extra argument.
Actual native warning groups are a separate required recording gate.
"""
import re

def derive(p,cs,*,base,rectangle):
 b=base
 b._require(type(p)is dict and set(p)=={'type','rows','columns','boxes','corners','roofs','floors','digits','strongDigits'},'Exact Type6 premise fields required')
 b._require(type(p['type'])is int and p['type']==6,'Unique Rectangle Type6 required')
 rows=rectangle._indices(p['rows'],2,'rectangle rows');cols=rectangle._indices(p['columns'],2,'rectangle columns');corners=[r*9+c for r in rows for c in cols]
 b._require(b._cells(p['corners'],4)==corners and all(i in cs for i in corners),'All four corners must be blank')
 boxes=sorted({i//27*3+i%9//3 for i in corners});b._require(len(boxes)==2 and rectangle._indices(p['boxes'],2,'rectangle boxes')==boxes,'Exactly two boxes required')
 roofs=b._cells(p['roofs'],2);floors=b._cells(p['floors'],2);pair=b._digits(p['digits'],2)
 b._require(roofs==sorted(roofs)and floors==sorted(floors)and not set(roofs)&set(floors)and set(roofs)|set(floors)==set(corners),'Exact corner partition required')
 b._require(roofs[0]//9!=roofs[1]//9 and roofs[0]%9!=roofs[1]%9,'Expanded corners must be diagonal; non-diagonal is a different pattern')
 b._require(all(cs[i]==pair for i in floors)and all(pair<cs[i]for i in roofs),'Two exact pair corners and two expanded pair corners required')
 units=[*rows,*[9+c for c in cols]];strong=sorted(d for d in pair if all(b._live(cs,b.UNITS[u],d)==set(corners)&b.UNITS[u]for u in units))
 b._require(strong and b._digits(p['strongDigits'],len(strong))==set(strong),'Declare all pair digits confined to the four corners in BOTH rows and BOTH columns')
 return {(i,d)for i in roofs for d in strong},b._cell_frames(corners),b._labels(cs,corners)

def validate(e,*,base,rectangle,unique_root):
 b=base
 try:
  b._require(type(e)is dict and e.get('slug','unique-rectangle-type-6')=='unique-rectangle-type-6','Wrong Type6 namespace')
  text=e['grid'];b._require(type(text)is str and re.fullmatch('[0-9]{81}',text),'Exact starting grid required');grid=list(map(int,text));cs=b._candidates(grid);b._consistent(grid,cs);b._require(not b._forced(grid,cs),'Initial position must have zero singles')
  premise=e['uniquenessPremise'];b._require(type(premise)is dict and set(premise)=={'kind','solutionCount'}and premise['kind']=='unique-root'and type(premise['solutionCount'])is int and premise['solutionCount']==1,'Explicit unique-root premise required');unique_root(text)
  targets,frames,labels=derive(e['pattern'],cs,base=b,rectangle=rectangle);claimed=[b._choice(q)for q in e['targets']];b._require(len(claimed)==len(set(claimed))and set(claimed)==targets,'Keep every Type6 elimination; no target trimming')
  b._appearance(e['frames'],frames,4,'Type6 frames');b._appearance(e['labels'],labels,3,'Type6 labels');rectangle.refutations(e,grid,cs,targets,base=b)
 except (KeyError,TypeError,IndexError,AttributeError)as ex:raise ValueError('Malformed Type6 example')from ex

def validate_story(data,e,*,base,common,rectangle_stories):
 rectangle_stories.validate_refutation_story(data,e,common,base)


def require_suitable(e,*,suitability):
 """Reject the same targets reached by the existing ordinary prerequisite rules."""
 s=suitability
 def earlier(grid,cs):
  yield from s.deductions(grid,cs,10)
  for fn in (s.skyscraper_deductions,s.kite_deductions,s.xy_wing_deductions,s.xyz_wing_deductions,s.w_wing_deductions,s.empty_rectangle_deductions):yield from fn(grid,cs)
 rules=(*s.EMPTY_RECTANGLE_SIMPLER_RULES,'empty-rectangle','jellyfish')
 return s._require_suitable(e,rules,'UR6 ordinary prerequisites: intersections, subsets through four, fish through Jellyfish, Skyscraper, Kite, XY/XYZ/W-Wing and Empty Rectangle, including repeated deductions',earlier)
