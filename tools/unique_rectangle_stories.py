"""Bind conditional swaps to exact native uniqueness-only warning groups."""
def validate_story(data,e,common,base,require):
    corners=e['pattern']['corners'];outcomes=e['branchOutcomes'];checks=data.get('expected',{})
    good=[0]+[n for n,o in enumerate(outcomes,1) if o['kind']=='valid']
    expected=[{'slot':n,'cells':corners} for n,o in enumerate(outcomes,1) if o['kind']=='uniqueness-contradiction']
    declared=checks.get('uniquenessWarnings')
    require(type(declared) is list,'Exact uniqueness groups must be checked by the native exporter')
    for group in declared:
        require(type(group) is dict and set(group)=={'slot','cells'},'Wrong uniqueness warning assertion')
        base._integer(group['slot'],len(outcomes)+1,'uniqueness warning slot',1);base._cells(group['cells'],4)
    require(declared==expected,'Assert only the intended four-corner group for each rejected trial')
    base._cells(checks.get('validSlots'))
    presentation=data.get('presentation',{});premise=presentation.get('uniquenessPremise')
    require(type(premise) is dict and premise==e['uniquenessPremise'] and type(premise.get('solutionCount')) is int,'Explain the verified unique-root premise explicitly')
    common.validate_story(data,e,valid_slots=good)
    common.validate_warning_views(data,[k for k,o in enumerate(outcomes) if o['kind']=='uniqueness-contradiction'])


def validate_refutation_story(data,e,common,base):
    """Per-target refutation copies: Root alone stays valid, each copy shows the warning."""
    from copy import deepcopy
    b=base;checks=data.get('expected',{});presentation=data.get('presentation',{})
    b._require(data.get('grid')==e['grid'] and data.get('final',[])==[],'Keep original shared root without hidden final edits')
    coverage=presentation.get('coverage')
    b._require(type(coverage) is dict and coverage==e['coverage'],'Show the per-target refutation coverage')
    b._integer(checks.get('boards'),7,'board count',2)
    b._require(checks['boards']==len(e['branches'])+1,'Exactly Root plus one copy per target required')
    slots=checks.get('validSlots');b._require(type(slots) is list,'Valid slots list required')
    for slot in slots:b._integer(slot,7,'valid slot')
    b._require(slots==[0],'Only Root is asserted valid; copies are rejected refutations')
    for key in ('crowdedWarnings','invalidSlots'):
        b._require(checks.get(key,[])==[],'Do not substitute ordinary or generic invalidity for uniqueness')
    targets=set(map(tuple,e['targets']))
    removals=[[i//9,i%9,d,False] for i,d in e['targets']]
    retained=[[r,c,d,True] for r,c,d in e['labels'] if (r*9+c,d) not in targets]
    notes=checks.get('notes');b._require(type(notes) is list,'Actual Root notes list required')
    for q in notes:
        b._require(type(q) is list and len(q)==4,'Typed note quadruple required')
        b._integer(q[0],9,'note row');b._integer(q[1],9,'note column');b._integer(q[2],10,'note digit',1)
        b._require(type(q[3]) is bool,'Actual Boolean note flag required')
    b._require(notes==removals+retained,'Remove only the targets and retain the other pattern notes')
    projected=deepcopy(data);projected['expected']['notes']=removals
    projected,shown=_without_corner_fills(projected,e,b)
    validate_story(projected,shown,common,b,b._require)


def _corner_fills(e,b):
    """(copy, step) of each unforced corner fill the refutation rule admitted."""
    out=[]
    for k,branch in enumerate(e['branches']):
        state=list(map(int,e['grid']))
        for n,(i,d) in enumerate(branch):
            current=b._candidates(state)
            if n and (i,d) not in b._forced(state,current):out.append((k,n))
            state[i]=d
    return out


def _without_corner_fills(data,e,b):
    """Check each corner-fill wheel gesture, then hide it from the shared forced-fill gate."""
    from copy import deepcopy
    witnesses=_corner_fills(e,b);frames=data['frames'];drop=set()
    for k,n in witnesses:
        i,d=e['branches'][k][n];at={'part':'cell','cell':[i//9,i%9]}
        start=next(x for x,f in enumerate(frames) if f['do']=='tap' and f.get('at')=={'part':'slot','slot':k+2})
        down=next(x for x in range(start,len(frames)) if frames[x]['do']=='down' and frames[x].get('at')==at and x not in drop)
        r,c=divmod(d-1,3)
        group=frames[down-1:down+6]
        b._require([f['do'] for f in group]==['hover','down','move','ready','up','depart','hide'] and group[0].get('at')==at
                   and group[2].get('at')=={**at,'offset':[1.2*(c-1),1.2*(r-1)]} and group[3].get('digit')==d,
                   'The corner fill must use its own directional wheel choice')
        drop|=set(range(down-1,down+6))
    data=deepcopy(data);data['frames']=[f for x,f in enumerate(frames) if x not in drop]
    shown=deepcopy(e);gone=set(witnesses)
    shown['branches']=[[q for n,q in enumerate(br) if (k,n) not in gone] for k,br in enumerate(e['branches'])]
    checks=data['expected']
    checks['slotFills']=[[s,i//9,i%9,d] for s,br in enumerate(shown['branches'],1) for i,d in br]
    checks['fills']=[[i//9,i%9,0] for i in sorted({i for br in shown['branches'] for i,d in br})]
    return data,shown
