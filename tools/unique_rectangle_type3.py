"""UR3 virtual naked-pair profile, not all UR Type3 subsets.

Two floors exactly XY; two non-diagonal roofs contain XY plus nonempty extras.
The UNION of roof extras is exactly E={a,b}. One actual bivalue E partner and
both roofs lie in one declared house. Placing a target extra in a cell that sees
the roofs and partner forces the partner, strips both roof extras, and leaves an
exchangeable XY rectangle; each target is refuted on its own copy.

Inject canonical intermediate_proofs as base, unique_rectangle as rectangle,
and unique_rectangle_type2 as ur2 (only its structural conditional_swap).
No solution payload; copies are checked by unique_rectangle.refutations.
"""
from copy import deepcopy
import re


def derive(p,cs,*,base,rectangle):
    b=base
    b._require(type(p) is dict and type(p.get('type')) is int and p['type']==3
               and p.get('profile')=='virtual-naked-pair','Bounded UR3 virtual-pair profile required')
    rows=rectangle._indices(p['rows'],2,'rectangle rows');cols=rectangle._indices(p['columns'],2,'rectangle columns')
    corners=[r*9+c for r in rows for c in cols]
    b._require(b._cells(p['corners'],4)==corners and all(i in cs for i in corners),'Four originally blank corners required')
    boxes=sorted({i//27*3+i%9//3 for i in corners})
    b._require(len(boxes)==2 and rectangle._indices(p['boxes'],2,'rectangle boxes')==boxes,'Exactly two boxes required')
    roofs=b._cells(p['roofs'],2);floors=b._cells(p['floors'],2)
    b._require(roofs==sorted(roofs) and floors==sorted(floors) and not set(roofs)&set(floors)
               and set(roofs)|set(floors)==set(corners),'Roof/floor partition required')
    b._require(roofs[0]//9==roofs[1]//9 or roofs[0]%9==roofs[1]%9,'Roofs must be non-diagonal')
    pair=b._digits(p['digits'],2);extras=b._digits(p['extraDigits'],2)
    b._require(not pair&extras,'Extras must be outside XY')
    b._require(all(cs[i]==pair for i in floors) and all(pair<cs[i] for i in roofs),'Exact XY floors and expanded XY roofs required')
    actual=set().union(*(cs[i]-pair for i in roofs))
    b._require(actual==extras,'Declare exactly the complete two-digit roof-extra union')
    partner=b._integer(p['partner'],81,'real subset partner')
    unit=b._unit(p)
    b._require(partner not in corners and partner in cs and cs[partner]==extras
               and set(roofs)|{partner}<=unit,'One exact bivalue extra partner in a shared house required')
    common_units=[(n,u) for n,u in enumerate(b.UNITS) if set(roofs)|{partner}<=u]
    scope=set().union(*(u for n,u in common_units))-set(corners)-{partner}
    targets={(i,d) for i in scope for d in cs.get(i,set())&extras}
    b._require(targets,'Virtual subset must eliminate a candidate')
    frames=b._cell_frames(corners)|{b._frame(('row','column','box')[n//9],n%9) for n,u in common_units}
    labels=b._labels(cs,set(corners)|{partner})
    choices=[[i,d] for i in roofs for d in sorted(cs[i]-pair)]
    return targets,frames,labels,choices




def trials(e,grid,cs,targets,*,base,rectangle):
    rectangle.refutations(e,grid,cs,targets,base=base)


def validate(e,*,base,rectangle,ur2,unique_root):
    b=base
    try:
        b._require(type(e) is dict and e.get('slug','unique-rectangle-type-3')=='unique-rectangle-type-3','Wrong UR3 namespace')
        text=e['grid'];b._require(type(text) is str and re.fullmatch(r'[0-9]{81}',text),'Invalid original shared grid')
        grid=list(map(int,text));cs=b._candidates(grid);b._consistent(grid,cs)
        b._require(not b._forced(grid,cs),'Root must start at zero ordinary singles')
        premise=e['uniquenessPremise']
        b._require(type(premise) is dict and set(premise)=={'kind','solutionCount'} and premise['kind']=='unique-root'
                   and type(premise['solutionCount']) is int and premise['solutionCount']==1,'Typed unique-root premise required')
        if 'solutionCount' in e:b._require(type(e['solutionCount']) is int and e['solutionCount']==1,'No two original solutions claim')
        targets,frames,labels,choices=derive(e['pattern'],cs,base=b,rectangle=rectangle)
        unique_root(text)  # ONLY the original shared root; never the alternatives.
        ur2.conditional_swap(e['pattern'],grid,rectangle=rectangle)
        for raw in [e['targets']]+([e['pattern']['eliminations']] if 'eliminations' in e['pattern'] else []):
            b._require(type(raw) is list,'Targets list required');claimed=[b._choice(q) for q in raw]
            b._require(len(claimed)==len(set(claimed)) and set(claimed)==targets,'All and only all-common-house subset targets required')
        b._appearance(e['frames'],frames,4,'UR3 reveal frames');b._appearance(e['labels'],labels,3,'UR3 reveal labels')
        trials(e,grid,cs,targets,base=b,rectangle=rectangle)
    except (KeyError,TypeError,IndexError,AttributeError) as error:
        raise ValueError('Malformed UR3 virtual-pair fixture') from error


def validate_story(data,e,*,common,base,rectangle_stories):
    """Each copy refutes one target note; Root alone stays valid."""
    b=base;presentation=data.get('presentation',{});premise=presentation.get('uniquenessPremise')
    b._require(type(premise) is dict and set(premise)=={'kind','solutionCount'} and premise['kind']=='unique-root'
               and type(premise['solutionCount']) is int and premise['solutionCount']==1
               and premise==e['uniquenessPremise'],'Typed displayed original uniqueness premise required')
    rectangle_stories.validate_refutation_story(data,e,common,b)
