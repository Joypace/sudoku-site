"""UR Type2: each target Z is refuted on its own copy by the unique-root premise.

Placing Z in a cell that sees both roofs leaves all four corners with only X/Y,
an exchangeable rectangle; unique_rectangle.refutations checks each copy.

Dependencies are injected canonical Site modules: intermediate_proofs (base),
unique_rectangle (rectangle), and unique_root(text), which MUST raise unless
that ORIGINAL raw root has exactly one solution. No answer payload is used.
"""
from copy import deepcopy
import re


def derive(p, cs, *, base, rectangle):
    b=base
    b._require(type(p) is dict and type(p.get('type')) is int and p['type']==2,'UR Type2 required')
    rows=rectangle._indices(p['rows'],2,'rectangle rows')
    cols=rectangle._indices(p['columns'],2,'rectangle columns')
    corners=[r*9+c for r in rows for c in cols]
    b._require(b._cells(p['corners'],4)==corners and all(i in cs for i in corners),'Four original blank rectangle corners required')
    boxes=sorted({i//27*3+i%9//3 for i in corners})
    b._require(len(boxes)==2 and rectangle._indices(p['boxes'],2,'rectangle boxes')==boxes,'Exactly two rectangle boxes required')
    pair=b._digits(p['digits'],2);z=b._integer(p['extra'],10,'roof extra',1)
    b._require(z not in pair,'Roof extra must differ from swap pair')
    roofs=b._cells(p['roofs'],2);floors=b._cells(p['floors'],2)
    b._require(roofs==sorted(roofs) and floors==sorted(floors) and set(roofs)|set(floors)==set(corners)
               and not set(roofs)&set(floors),'Roofs and floors must partition the rectangle')
    b._require(roofs[0]//9==roofs[1]//9 or roofs[0]%9==roofs[1]%9,'Type2 roofs must be non-diagonal')
    b._require(all(cs[i]==pair for i in floors) and all(cs[i]==pair|{z} for i in roofs),'Floors exactly XY and roofs exactly XYZ required')
    targets=b._common(cs,roofs,z,excluded=corners)
    b._require(targets,'Roof disjunction must eliminate a candidate')
    return targets,b._cell_frames(corners),b._labels(cs,corners)


def conditional_swap(p, grid, *, rectangle):
    """Structural conditional completion bijection; these are NOT two solutions."""
    for flip in (0,1):
        hypothetical=grid.copy()
        for r,row in enumerate(p['rows']):
            for c,col in enumerate(p['columns']):
                hypothetical[row*9+col]=p['digits'][(r+c+flip)%2]
        rectangle._rectangle_swap(p,hypothetical)


def trials(e, grid, cs, targets, *, base, rectangle):
    rectangle.refutations(e,grid,cs,targets,base=base)


def validate(e, *, base, rectangle, unique_root):
    b=base
    try:
        b._require(type(e) is dict and e.get('slug','unique-rectangle-type-2')=='unique-rectangle-type-2','Wrong UR2 namespace')
        text=e['grid'];b._require(type(text) is str and re.fullmatch(r'[0-9]{81}',text),'Invalid original grid')
        grid=list(map(int,text));cs=b._candidates(grid);b._consistent(grid,cs)
        b._require(not b._forced(grid,cs),'Root must have zero ordinary singles')
        premise=e['uniquenessPremise']
        b._require(type(premise) is dict and set(premise)=={'kind','solutionCount'} and premise['kind']=='unique-root'
                   and type(premise['solutionCount']) is int and premise['solutionCount']==1,'Explicit unique original root required')
        if 'solutionCount' in e:b._require(type(e['solutionCount']) is int and e['solutionCount']==1,'No two actual original solutions claim')
        targets,frames,labels=derive(e['pattern'],cs,base=b,rectangle=rectangle)
        unique_root(text)  # Exactly one call, on the unmodified ORIGINAL root.
        conditional_swap(e['pattern'],grid,rectangle=rectangle)
        for raw in [e['targets']]+([e['pattern']['eliminations']] if 'eliminations' in e['pattern'] else []):
            b._require(type(raw) is list,'Targets list required');claimed=[b._choice(q) for q in raw]
            b._require(len(claimed)==len(set(claimed)) and set(claimed)==targets,'All and only common roof-Z targets required')
        b._appearance(e['frames'],frames,4,'Rectangle reveal frames');b._appearance(e['labels'],labels,3,'Rectangle reveal labels')
        trials(e,grid,cs,targets,base=b,rectangle=rectangle)
    except (KeyError,TypeError,IndexError,AttributeError) as error:
        raise ValueError('Malformed UR Type2 certificate') from error


def validate_story(data,e,*,common,base,rectangle_stories):
    """Each copy refutes one target note; Root alone stays valid."""
    b=base;presentation=data.get('presentation',{});premise=presentation.get('uniquenessPremise')
    b._require(type(premise) is dict and set(premise)=={'kind','solutionCount'} and premise['kind']=='unique-root'
               and type(premise['solutionCount']) is int and premise['solutionCount']==1
               and premise==e['uniquenessPremise'],'Typed displayed original uniqueness premise required')
    rectangle_stories.validate_refutation_story(data,e,common,b)
