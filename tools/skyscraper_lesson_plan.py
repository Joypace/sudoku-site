"""Focus-digit consumer for Skyscraper, Two-String Kite and XY-Wing. Structural admission; no solver or runtime claims.

The caller supplies the ORIGINAL owning proof and ordinary-position functions.
Actual forcedness, prefix validity and target opposition require separate Core
qualification. This proposal does not infer those facts from a valid old tree.
"""
import json
import hashlib
import copy
import importlib.util
from pathlib import Path
_choice_spec=importlib.util.spec_from_file_location('public_complete_choice_sets',Path(__file__).with_name('lesson_choice_sets.py'))
_choice_sets=importlib.util.module_from_spec(_choice_spec);_choice_spec.loader.exec_module(_choice_sets)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def same(a, b):
    return canonical(a) == canonical(b)


def integer(v, low, high):
    require(type(v) is int and low <= v <= high, 'Exact bounded integer required')


def _validate_xy_wing(example,plan,cs):
    p=example['pattern'];d=p['digit'];pivot=p['pivot'];wings=sorted(p['wings']);cells=sorted([pivot,*wings])
    highlight={'frames':[[i//9,i%9,1,1]for i in cells],
               'labels':sorted([[i//9,i%9,v]for i in cells for v in cs[i]])}
    require(same(plan['highlight'],highlight),'Exact proved highlight required')
    cover={'kind':'at-least-one-wing-digit','digit':d,'pivot':pivot,'wings':wings,'exclusive':False}
    require(same(plan['coverage'],cover),'XY-Wing cover needs both focus placements; exclusivity is not assumed')
    require(same(plan['demonstrationBranches'],[[[i,d]]for i in wings]),'FIRST fill must be focus-digit wing placement; no other-digit/padded moves')
    return highlight


def _validate_swordfish(example,plan,cs):
    # The original owning fish proof has already checked geometry, full targets,
    # actual ordinary forced tails and exhaustive tagged unit coverage.
    d=example['pattern']['digit']; cover=example['branchCoverage']
    highlight={k:example[k]for k in ['frames','labels']}
    require(same(plan['highlight'],highlight),'Exact proved highlight required')
    require(same(plan['coverage'],cover),'Complete named unit focus-placement cover required')
    require(same(plan['demonstrationBranches'],example['branches']),'Exact focus-first forced branches required')
    return highlight


def presentation_targets(example, profile):
    if profile not in ('x-wing','pointing','claiming'): return example['targets']
    d=example['digit'];integer(d,1,9)
    require(type(example['targets'])is list and example['targets'],'Original X-Wing targets required')
    for i in example['targets']:integer(i,0,80)
    require(len(set(example['targets']))==len(example['targets']),'Duplicate X-Wing target')
    return [[i,d]for i in example['targets']]


def _validate_x_wing(example,plan,cs):
    d=example['digit'];integer(d,1,9)
    require(type(plan['focusDigit'])is int and plan['focusDigit']==d,'Technique conclusion digit required')
    columns=example['orientation']=='columns';axis=lambda i:i%9 if columns else i//9
    for key,count in [('bases',2),('covers',2),('corners',4)]:
        require(type(example[key])is list and len(example[key])==count,'Exact X-Wing geometry required')
        for i in example[key]:integer(i,0,80 if key=='corners'else 8)
        require(len(set(example[key]))==count,'Distinct X-Wing geometry required')
    highlight={'frames':[[0,b,9,1]if columns else[b,0,1,9]for b in example['bases']],
               'labels':[[i//9,i%9,d]for i in sorted(example['corners'])]}
    require(same(plan['highlight'],highlight),'Exact proved highlight required')
    places=sorted(i for i in example['corners']if axis(i)==example['bases'][0])
    cover={'kind':'unit-digit-placements','unit':'column'if columns else'row','unitIndex':example['bases'][0],'digit':d,'positions':places}
    require(same(plan['coverage'],cover),'Complete named unit focus-placement cover required')
    raw=example['branches'];require(type(raw)is list and len(raw)==2,'Two X-Wing demonstrations required')
    for b in raw:
        require(type(b)is list and len(b)==2,'Original diagonal branch required')
        for i in b:integer(i,0,80)
    branches=[[[i,d],[j,d]]for i,j in sorted(raw)]
    require(same(plan['demonstrationBranches'],branches),'Exact focus-first forced branches required')
    return highlight


def _validate_naked_pair(example,plan,cs):
    require(type(plan)is dict and set(plan)=={'schema','profile','techniqueDigits','highlight','demonstrationBranches','coverage'},'Exact pair constraint plan required')
    integer(plan['schema'],1,1);require(plan['profile']=='naked-pair','Trusted pair route required')
    pair=example['pair'];digits=sorted(example['digits']);require(same(plan['techniqueDigits'],digits),'Both reserved pair digits required')
    u,n=example['unit'],example['unitIndex'];unitframe={'row':[n,0,1,9],'column':[0,n,9,1],'box':[n//3*3,n%3*3,3,3]}[u]
    frames=sorted([unitframe,*[[i//9,i%9,1,1]for i in pair]]);highlight={'frames':frames,'labels':sorted([[i//9,i%9,d]for i in pair for d in digits])}
    require(same(plan['highlight'],highlight),'Actual pair cells, reserved notes and shared group required')
    first=pair[0];expected={'kind':'cell','cell':first,'choices':[[first,d]for d in digits]}
    require(same(plan['coverage'],expected),'Complete first-cell choice set required')
    _choice_sets.validate([b[0]for b in plan['demonstrationBranches']],expected,cs)
    require(same(plan['demonstrationBranches'],example['branches']),'Only the actual forced partner follows each founding choice')
    return highlight


def _locked_pair_branches(example):
    def related(a,b):return a//9==b//9 or a%9==b%9 or(a//27,a%9//3)==(b//27,b%9//3)
    def opposed(first,target):return first[1]==target[1]and related(first[0],target[0])
    result=[]
    for original in example['branches']:
        result.append(original[:1]if all(opposed(original[0],t)for t in example['targets'])else original)
    return result

def _validate_locked_pair(example,plan,cs):
    require(type(plan)is dict and set(plan)=={'schema','profile','techniqueDigits','highlight','demonstrationBranches','coverage'},'Exact pair constraint plan required')
    integer(plan['schema'],1,1);require(plan['profile']=='locked-pair','Trusted pair route required')
    pair=example['pair'];digits=sorted(example['digits']);require(same(plan['techniqueDigits'],digits),'Both reserved pair digits required')
    kind,n=example['unit'],example['unitIndex'];box=example['boxIndex'];line=[n,0,1,9]if kind=='row'else[0,n,9,1]
    frames=sorted([line,[box//3*3,box%3*3,3,3],*[[i//9,i%9,1,1]for i in pair]])
    highlight={'frames':frames,'labels':sorted([[i//9,i%9,d]for i in pair for d in digits])}
    require(same(plan['highlight'],highlight),'Actual pair, line and box highlight required')
    expected={'kind':'cell','cell':pair[0],'choices':[[pair[0],d]for d in digits]}
    require(same(plan['coverage'],expected),'Complete first-cell choice set required')
    _choice_sets.validate([b[0]for b in plan['demonstrationBranches']],expected,cs)
    require(same(plan['demonstrationBranches'],_locked_pair_branches(example)),'Actual complete-cell branches must stop at the full goal')
    return highlight


def _validate_hidden_pair(example,plan,cs):
    pair=sorted(example['pair']);digits=sorted(example['digits']);focus=plan['focusDigit'];integer(focus,1,9)
    require(focus in digits,'Reserved pair focus required')
    other=next(d for d in digits if d!=focus)
    unit=example['unit'];n=example['unitIndex']
    frame=[n,0,1,9]if unit=='row'else[0,n,9,1]if unit=='column'else[n//3*3,n%3*3,3,3]
    highlight={'frames':[frame],
               'labels':[[i//9,i%9,d]for i in pair for d in digits]}
    require(same(plan['highlight'],highlight),'Exact proved highlight required')
    cover={'kind':'hidden-pair-permutations','unit':example['unit'],'unitIndex':example['unitIndex'],'pair':pair,'digits':digits,'focusDigit':focus}
    require(same(plan['coverage'],cover),'Complete reserved pair assignments required')
    a,b=pair;branches=[[[a,focus],[b,other]],[[b,focus],[a,other]]]
    require(same(plan['demonstrationBranches'],branches),'Both copies start with same reserved digit; exact opposite SINGLE follows')
    return highlight


def _validate_pointing(example,plan,cs):
    require(type(plan)is dict and set(plan)=={'schema','profile','focusDigit','highlight','demonstrationBranches','coverage'},'Exact lessonPlan schema required')
    integer(plan['schema'],1,1);require(plan['profile']=='pointing','Trusted profile differs')
    digit=example['digit'];integer(plan['focusDigit'],1,9);require(plan['focusDigit']==digit,'Pointing digit required')
    positions=sorted(example['positions']);box=example['boxIndex']
    highlight={'frames':[[box//3*3,box%3*3,3,3]],'labels':[[i//9,i%9,digit]for i in positions]}
    require(same(plan['highlight'],highlight),'Exact proved source-box highlight required')
    cover={'kind':'source-box-digit-positions','boxIndex':box,'digit':digit,'positions':positions}
    require(same(plan['coverage'],cover),'Every source-box digit position required')
    require(same(plan['demonstrationBranches'],[[[i,digit]]for i in positions]),'Each complete case first fills the focus digit; no padded forced moves')
    return highlight


def _validate_claiming(example,plan,cs):
    require(type(plan)is dict and set(plan)=={'schema','profile','focusDigit','highlight','demonstrationBranches','coverage'},'Exact lessonPlan schema required')
    integer(plan['schema'],1,1);require(plan['profile']=='claiming','Trusted profile differs')
    digit=example['digit'];integer(plan['focusDigit'],1,9);require(plan['focusDigit']==digit,'Claiming digit required')
    positions=sorted(example['positions']);kind=example['line'];line=example['lineIndex']
    highlight={'frames':[[line,0,1,9]if kind=='row'else[0,line,9,1]],'labels':[[i//9,i%9,digit]for i in positions]}
    require(same(plan['highlight'],highlight),'Exact proved source-line highlight required')
    cover={'kind':'source-line-digit-positions','line':kind,'lineIndex':line,'digit':digit,'positions':positions}
    require(same(plan['coverage'],cover),'Every source-line digit position required')
    require(same(plan['demonstrationBranches'],[[[i,digit]]for i in positions]),'Each complete case first fills the focus digit; no padded forced moves')
    return highlight


_proofs_spec=importlib.util.spec_from_file_location('public_triple_intermediate_proofs',Path(__file__).with_name('intermediate_proofs.py'))
_proofs=importlib.util.module_from_spec(_proofs_spec);_proofs_spec.loader.exec_module(_proofs)


def _validate_naked_triple(example,plan,cs):
    """Complete candidates of ONE triple cell, then only actual SINGLE fills, stopping at the full goal."""
    require(type(plan)is dict and set(plan)=={'schema','profile','techniqueDigits','highlight','demonstrationBranches','coverage'},'Exact triple constraint plan required')
    integer(plan['schema'],1,1);require(plan['profile']=='naked-triple','Trusted triple route required')
    p=example['pattern'];cells=p['cells'];digits=sorted(p['digits']);require(same(plan['techniqueDigits'],digits),'All three triple digits required')
    kind,n=p['unit'],p['unitIndex'];unit=[n,0,1,9]if kind=='row'else[0,n,9,1]if kind=='column'else[n//3*3,n%3*3,3,3]
    highlight={'frames':sorted([unit,*[[i//9,i%9,1,1]for i in cells]]),'labels':sorted([[i//9,i%9,d]for i in cells for d in sorted(cs[i])])}
    require(same(plan['highlight'],highlight),'Actual triple cells/unit highlight required')
    first=plan['coverage'].get('cell')if type(plan['coverage'])is dict else None
    require(first in cells,'Founding cell must be a triple cell')
    expected={'kind':'cell','cell':first,'choices':[[first,d]for d in sorted(cs[first])]}
    require(same(plan['coverage'],expected),'Complete first-cell choice set required')
    branches=plan['demonstrationBranches'];require(type(branches)is list and branches and all(type(b)is list and b for b in branches),'Typed branches required')
    _choice_sets.validate([b[0]for b in branches],expected,cs)
    targets=[tuple(t)for t in example['targets']]
    def reached(g,options):return all(g[i]!=d and d not in options.get(i,())for i,d in targets)
    grid=list(map(int,example['grid']))
    for branch in branches:
        current=list(grid);options=_proofs._candidates(current)
        for k,q in enumerate(branch):
            require(type(q)is list and len(q)==2,'Typed triple choice required');i,d=q;integer(i,0,80);integer(d,1,9)
            require(d in options.get(i,()),'Branch fill must be an available candidate')
            require(not reached(current,options),'Branch must stop at the full goal')
            if k:require((i,d)in _proofs._forced(current,options),'Continuation must be an actual SINGLE')
            current[i]=d;options=_proofs._candidates(current);_proofs._consistent(current,options)
        require(reached(current,options),'Branch must rule out ALL original targets')
    return highlight


CELL_CHOICE_V6=frozenset({'empty-rectangle','locked-triple','w-wing','xy-wing','xyz-wing'})


def _validate_cell_choice(example,plan,cs,profile):
    """Wing lessons: every candidate of ONE pattern cell, then only actual SINGLE fills, stopping at the full goal."""
    require(type(plan)is dict and set(plan)=={'schema','profile','techniqueDigits','highlight','demonstrationBranches','coverage'},'Exact cell-choice plan required')
    integer(plan['schema'],1,1);require(plan['profile']==profile,'Trusted route required')
    p=example['pattern'];cells=[p['pivot'],*p['wings']]if 'pivot' in p else list(p['cells'])if 'cells' in p else list(p['link'])if 'cells' in p else list(p['link'])
    require(same(plan['techniqueDigits'],sorted({*p.get('digits',[]),*([p['digit']]if 'digit' in p else[])})),'Technique digits required')
    if 'pivot' in p:highlight={'frames':[[i//9,i%9,1,1]for i in sorted(cells)],'labels':sorted([[i//9,i%9,v]for i in cells for v in cs[i]])}
    else:highlight={k:example[k]for k in ['frames','labels']}
    require(same(plan['highlight'],highlight),'Actual pattern highlight required')
    first=plan['coverage'].get('cell')if type(plan['coverage'])is dict else None
    require(first in cells,'Founding cell must be a pattern cell')
    expected={'kind':'cell','cell':first,'choices':[[first,d]for d in sorted(cs[first])]}
    require(same(plan['coverage'],expected),'Complete first-cell choice set required')
    branches=plan['demonstrationBranches'];require(type(branches)is list and branches and all(type(b)is list and b for b in branches),'Typed branches required')
    _choice_sets.validate([b[0]for b in branches],expected,cs)
    targets=[tuple(t)for t in example['targets']]
    def reached(g,options):return all(g[i]!=d and d not in options.get(i,())for i,d in targets)
    grid=list(map(int,example['grid']))
    for branch in branches:
        current=list(grid);options=_proofs._candidates(current)
        for k,q in enumerate(branch):
            require(type(q)is list and len(q)==2,'Typed choice required');i,d=q;integer(i,0,80);integer(d,1,9)
            require(d in options.get(i,()),'Branch fill must be an available candidate')
            require(not reached(current,options),'Branch must stop at the full goal')
            if k:require((i,d)in _proofs._forced(current,options),'Continuation must be an actual SINGLE')
            current[i]=d;options=_proofs._candidates(current);_proofs._consistent(current,options)
        require(reached(current,options),'Branch must rule out ALL original targets')
    return highlight


def _validate_locked_triple(example,plan,cs):
    require(type(plan)is dict and set(plan)=={'schema','profile','focusDigit','highlight','demonstrationBranches','coverage'},'Exact lessonPlan schema required')
    integer(plan['schema'],1,1);require(plan['profile']=='locked-triple','Trusted profile differs')
    p=example['pattern'];cells=sorted(p['cells']);digits=sorted(p['digits']);focus=plan['focusDigit'];integer(focus,1,9)
    require(focus in digits and any(d==focus for i,d in example['targets']),'Conclusion focus digit required')
    highlight={'frames':example['frames'],'labels':sorted([[i//9,i%9,d]for i in cells for d in cs[i]])}
    require(same(plan['highlight'],highlight),'Exact complete triple unit and note highlight required')
    positions=[i for i in cells if focus in cs[i]]
    cover={'kind':'reserved-triple-focus-placements','unit':p['unit'],'unitIndex':p['unitIndex'],'boxIndex':p['boxIndex'],'cells':cells,'digits':digits,'focusDigit':focus,'positions':positions}
    require(same(plan['coverage'],cover),'Complete reserved focus-placement cover required')
    branches=plan['demonstrationBranches'];require(type(branches)is list and len(branches)==len(positions),'Every focus placement required')
    required={d for i,d in example['targets']}
    for start,b in zip(positions,branches):
        require(type(b)is list and 1<=len(b)<=3,'One focus and at most two named forced moves required')
        filled=set();used=set()
        for n,q in enumerate(b):
            require(type(q)is list and len(q)==2,'Typed triple choice required');i,d=q;integer(i,0,80);integer(d,1,9)
            require(i in cells and d in digits and i not in filled and d not in used,'Distinct subset cells/digits required')
            require(not required<=used,'No post-goal fill allowed')
            if n==0:require(same(q,[start,focus]),'Actual FIRST fill must be focus placement')
            filled.add(i);used.add(d)
        require(required<=used,'All original target digits must be excluded')
    return highlight


def _validate_hidden_triple(example,plan,cs):
    require(type(plan)is dict and set(plan)=={'schema','profile','focusDigit','highlight','demonstrationBranches','coverage'},'Exact lessonPlan schema required')
    integer(plan['schema'],1,1);require(plan['profile']=='hidden-triple','Trusted profile differs')
    p=example['pattern'];cells=sorted(p['cells']);digits=sorted(p['digits']);focus=plan['focusDigit'];integer(focus,1,9)
    require(focus in digits,'Reserved hidden triple focus required')
    highlight={'frames':example['frames'],'labels':sorted([[i//9,i%9,d]for i in cells for d in cs[i] if d in digits])}
    require(same(plan['highlight'],highlight),'Exact complete triple unit and note highlight required')
    positions=[i for i in cells if focus in cs[i]]
    cover={'kind':'hidden-triple-unit-focus-placements','unit':p['unit'],'unitIndex':p['unitIndex'],'cells':cells,'digits':digits,'focusDigit':focus,'positions':positions}
    require(same(plan['coverage'],cover),'Complete reserved focus-placement cover required')
    branches=plan['demonstrationBranches'];require(type(branches)is list and len(branches)==len(positions),'Every focus placement required')
    required={i for i,d in example['targets']}
    for start,b in zip(positions,branches):
        require(type(b)is list and 1<=len(b)<=3,'One focus and at most two named forced moves required')
        filled=set();used=set()
        for n,q in enumerate(b):
            require(type(q)is list and len(q)==2,'Typed triple choice required');i,d=q;integer(i,0,80);integer(d,1,9)
            require(i in cells and d in digits and i not in filled and d not in used,'Distinct subset cells/digits required')
            require(not required<=filled,'No post-goal fill allowed')
            if n==0:require(same(q,[start,focus]),'Actual FIRST fill must be focus placement')
            filled.add(i);used.add(d)
        require(required<=filled,'Every original extra-note cell must be filled')
    return highlight


def _validate_xyz_wing(example,plan,cs):
    require(type(plan)is dict and set(plan)=={'schema','profile','focusDigit','highlight','demonstrationBranches','coverage'},'Exact lessonPlan schema required')
    integer(plan['schema'],1,1);require(plan['profile']=='xyz-wing','Trusted profile differs')
    p=example['pattern'];d=p['digit'];integer(d,1,9)
    require(type(plan['focusDigit'])is int and plan['focusDigit']==d,'Technique conclusion digit required')
    pivot=p['pivot'];wings=sorted(p['wings']);cells=sorted([pivot,*wings])
    highlight={'frames':[[i//9,i%9,1,1]for i in cells], 'labels':sorted([[i//9,i%9,v]for i in cells for v in cs[i]])}
    require(same(plan['highlight'],highlight),'Exact proved highlight required')
    cover={'kind':'at-least-one-pattern-digit','digit':d,'pivot':pivot,'wings':wings,'exclusive':False}
    require(same(plan['coverage'],cover),'XYZ-Wing cover needs all three focus placements; exclusivity is not assumed')
    require(same(plan['demonstrationBranches'],[[[i,d]]for i in [pivot,*wings]]),'FIRST fill must be focus-digit wing placement; no other-digit/padded moves')
    return highlight


def _validate_w_wing(example,plan,cs):
    require(type(plan)is dict and set(plan)=={'schema','profile','focusDigit','highlight','demonstrationBranches','coverage'},'Exact lessonPlan schema required')
    integer(plan['schema'],1,1);require(plan['profile']=='w-wing','Trusted profile differs')
    p=example['pattern'];x,d=p['digits'];integer(d,1,9)
    require(type(plan['focusDigit'])is int and plan['focusDigit']==d,'Ordered technique conclusion digit required')
    highlight={k:example[k]for k in ['frames','labels']}
    require(same(plan['highlight'],highlight),'Exact proved pair and conjugate-link highlight required')
    cover={'kind':'at-least-one-linked-pair-digit','cells':p['cells'],'digits':[x,d],'link':p['link'],'unit':p['unit'],'unitIndex':p['unitIndex'],'exclusive':False}
    require(same(plan['coverage'],cover),'W-Wing needs both direct focus placements and exact conjugate link; cases may overlap')
    require(same(plan['demonstrationBranches'],[[[i,d]]for i in p['cells']]),'Every fresh copy must directly fill the target digit; no off-focus or padded fills')
    return highlight


def _validate_empty_rectangle(example,plan,cs):
    require(type(plan)is dict and set(plan)=={'schema','profile','focusDigit','highlight','demonstrationBranches','coverage'},'Exact lessonPlan schema required')
    integer(plan['schema'],1,1);require(plan['profile']=='empty-rectangle','Trusted profile differs')
    p=example['pattern'];d=p['digit'];integer(d,1,9)
    require(type(plan['focusDigit'])is int and plan['focusDigit']==d,'Technique digit required')
    highlight={k:example[k]for k in ['frames','labels']};require(same(plan['highlight'],highlight),'Exact proved box and link highlight required')
    cover={'kind':'empty-rectangle-pattern-digit-cover',**p,'positions':example['branchCoverage']['positions'],'exclusive':False};cover.pop('eliminations',None)
    require(same(plan['coverage'],cover),'Complete outer-link and surviving-arm cover required')
    require(same(plan['demonstrationBranches'],example['branches']),'Every ER copy must directly fill the technique digit, with no padding')
    return highlight


def _validate_turbot(example,plan,cs):
    require(type(plan)is dict and set(plan)=={'schema','profile','focusDigit','highlight','demonstrationBranches','coverage'},'Exact lessonPlan schema required')
    integer(plan['schema'],1,1);require(plan['profile']=='turbot-fish','Trusted profile differs')
    p=example['pattern'];d=p['digit'];integer(d,1,9)
    require(type(plan['focusDigit'])is int and plan['focusDigit']==d,'Technique digit required')
    highlight={k:example[k]for k in ['frames','labels']};require(same(plan['highlight'],highlight),'Exact proved strong and weak link highlight required')
    expected={'kind':'unit-digit',**p['units'][0],'digit':d,'choices':[[i,d]for i in sorted(p['links'][0])]}
    require(same(plan['coverage'],expected)and same(example['branchCoverage'],{'kind':'constraint-choice-set','constraint':expected}),'One complete declared conjugate constraint required')
    _choice_sets.validate([b[0]for b in plan['demonstrationBranches']],expected,cs)
    require(same(plan['demonstrationBranches'],example['branches']),'Complete constraint choices and actual SINGLE consequences differ')
    return highlight


def validate_plan(example, plan, *, proof, position):
    # Only explicitly implemented lesson profiles are admitted.
    profile=plan['profile']; require(profile in ('skyscraper','two-string-kite','xy-wing','swordfish','x-wing','naked-pair','hidden-pair','pointing','claiming','locked-pair','naked-triple','locked-triple','hidden-triple','xyz-wing','w-wing','empty-rectangle','turbot-fish'), 'Unsupported technique profile')
    proof(profile, example)
    grid, units, cs = position(example)
    if profile=='naked-pair':return _validate_naked_pair(example,plan,cs)
    if profile=='locked-pair':return _validate_locked_pair(example,plan,cs)
    if profile=='naked-triple':return _validate_naked_triple(example,plan,cs)
    if profile in CELL_CHOICE_V6:return _validate_cell_choice(example,plan,cs,profile)
    require(type(plan) is dict and set(plan) == {
        'schema', 'profile', 'focusDigit', 'highlight',
        'demonstrationBranches', 'coverage'}, 'Exact lessonPlan schema required')
    integer(plan['schema'], 1, 1)
    require(plan['profile'] == profile, 'Trusted profile differs')
    if profile=='pointing': return _validate_pointing(example,plan,cs)
    if profile=='claiming': return _validate_claiming(example,plan,cs)
    if profile=='hidden-pair': return _validate_hidden_pair(example,plan,cs)
    if profile=='naked-pair': return _validate_naked_pair(example,plan,cs)
    if profile=='locked-pair': return _validate_locked_pair(example,plan,cs)
    if profile=='naked-triple': return _validate_naked_triple(example,plan,cs)
    if profile=='locked-triple': return _validate_locked_triple(example,plan,cs)
    if profile=='hidden-triple': return _validate_hidden_triple(example,plan,cs)
    if profile=='w-wing': return _validate_w_wing(example,plan,cs)
    if profile=='empty-rectangle': return _validate_empty_rectangle(example,plan,cs)
    if profile=='turbot-fish': return _validate_turbot(example,plan,cs)
    if profile=='x-wing': return _validate_x_wing(example,plan,cs)
    p = example['pattern']; d = p['digit']; integer(d, 1, 9)
    require(type(plan['focusDigit']) is int and plan['focusDigit'] == d, 'Technique conclusion digit required')
    if profile=='swordfish': return _validate_swordfish(example,plan,cs)
    if profile=='xy-wing': return _validate_xy_wing(example,plan,cs)
    if profile=='xyz-wing': return _validate_xyz_wing(example,plan,cs)
    links = p['links']; kite=profile=='two-string-kite'
    if kite:
        require(links[0][0]//9==links[0][1]//9 and links[1][0]%9==links[1][1]%9,
                'Ordered row then column Kite strings required')
    kind = 'column' if kite or p['orientation']=='columns' else 'row'
    axis = lambda i: i % 9 if kind=='column' else i//9
    frames=[];labels=[]
    for number,link in enumerate(links):
        link_kind=('row' if number==0 else 'column') if kite else kind
        n=link[0]%9 if link_kind=='column' else link[0]//9
        require(all((i%9 if link_kind=='column' else i//9)==n for i in link), 'Named unit differs')
        unit=units[(9 if link_kind=='column' else 0)+n]
        actual=sorted(i for i in unit if d in cs.get(i,set()))
        require(actual==sorted(link) and len(actual)==2, 'Complete conjugate places required')
        frames.append([0,n,9,1] if link_kind=='column' else [n,0,1,9])
        labels.extend([[i//9,i%9,d]for i in actual])
    if kite:frames.sort()
    expected_highlight = {'frames': frames, 'labels': sorted(labels)}
    require(same(plan['highlight'], expected_highlight), 'Exact proved highlight required')
    # This profile chooses the second original strong unit, not founder values.
    places = sorted(links[1]); n = axis(places[0])
    coverage = {'kind': 'unit-digit-placements', 'unit': kind, 'unitIndex': n,
                'digit': d, 'positions': places}
    require(same(plan['coverage'], coverage), 'Complete named placement cover required')
    branches = plan['demonstrationBranches']
    require(type(branches) is list and len(branches) == len(places), 'All placement alternatives required')
    for b, i in zip(branches, places):
        require(type(b) is list and b and same(b[0], [i, d]), 'FIRST fill must be focus-digit placement')
        seen = [j for j in links[0] if any(i in u and j in u for u in units)]
        require(len(seen) <= 1, 'Named bridge topology differs')
        expected_branch = [[i, d]] + ([[next(j for j in links[0] if j not in seen), d]] if seen else [])
        require(same(b, expected_branch), 'Only exact named opposite-link tail; no padded fill')
        for q in b:
            require(type(q) is list and len(q) == 2, 'Exact choice required')
            integer(q[0], 0, 80); integer(q[1], 1, 9)
    require(len({b[0][0] for b in branches}) == len(places), 'Duplicate placement alternative')
    return expected_highlight


def validate_lesson_document(document, certificate_bytes, *, proof, position, share_grid):
    """Exact focus-first chapter ABI; document digest is canonical JSON, not file SHA."""
    if type(document)is dict and document.get('profile')=='naked-pair':return _naked_pair_document(document,certificate_bytes,proof=proof,position=position,share_grid=share_grid)
    if type(document)is dict and document.get('profile')in('locked-pair','naked-triple',*CELL_CHOICE_V6):return _locked_pair_document(document,certificate_bytes,proof=proof,position=position,share_grid=share_grid)
    require(type(document) is dict and set(document) == {'schema', 'protocol', 'profile',
        'slug', 'index', 'grid', 'shareURL', 'targets', 'focusDigit', 'highlight',
        'demonstrationBranches', 'coverage', 'theoremCertificateSHA256', 'qualification'},
        'Exact focus-first chapter document required')
    require(type(certificate_bytes) is bytes, 'Original certificate bytes required')
    e = json.loads(certificate_bytes)
    require(hashlib.sha256(canonical(e).encode('utf-8')).hexdigest() ==
            document['theoremCertificateSHA256'], 'Original canonical certificate differs')
    require(document['protocol'] == ('lesson-experience-v6'if document.get('profile')=='turbot-fish'else'lesson-experience-v5') and
            document['slug'] == document['profile'] and document['profile'] in ('skyscraper','two-string-kite','xy-wing','swordfish','x-wing','naked-pair','hidden-pair','pointing','claiming','locked-pair','naked-triple','locked-triple','hidden-triple','xyz-wing','w-wing','empty-rectangle','turbot-fish'), 'Trusted route differs')
    integer(document['index'], 1, 3)
    require(e.get('id') == f"example-{document['index']}", 'Certificate example identity differs')
    for key in ['grid', 'shareURL']:
        require(same(document[key], e[key]), 'Original puzzle/share/ALL targets differ')
    require(same(document['targets'],presentation_targets(e,document['profile'])), 'Original puzzle/share/ALL targets differ')
    require(share_grid(e['shareURL']) == e['grid'], 'Actual original share codec differs')
    proof(document['profile'], e)
    h = document['highlight']
    require(type(h) is dict and set(h) == {'kind', 'mechanism', 'frames', 'labels',
        'minimumOpaqueMs', 'showCount', 'totalWindowMs', 'provenance'}, 'Exact highlight ABI required')
    require(h['kind'] == 'lessonHighlight' and h['mechanism'] == 'RevealRun.show/RevealPainter',
            'Actual native annotation mechanism required')
    integer(h['showCount'], 1, 1); integer(h['totalWindowMs'], 2000, 2000)
    integer(h['minimumOpaqueMs'], 1500, 1500)
    require(h['provenance'] == 'proof-derived lesson annotation; no user gesture or state-derived overlay fabrication',
            'Truthful annotation provenance required')
    plan = {k: document[k] for k in ['schema', 'profile', 'focusDigit',
                                    'demonstrationBranches', 'coverage']}
    plan['highlight'] = {k: h[k] for k in ['frames', 'labels']}
    # Original owning theorem already ran above, before presentation checks.
    return validate_plan(e, plan, proof=lambda slug, original: None, position=position)


def validate_snapshot(state):
    require(type(state) is dict and {'boards', 'boardCount', 'canUndo', 'canRedo',
            'redo', 'displaySlot'} <= state.keys(), 'Full native state/history required')
    require(type(state['boards']) is list and state['boards'], 'Native boards required')
    integer(state['boardCount'], 1, 6)
    require(state['boardCount'] == len(state['boards']), 'Board count differs')
    require(type(state['canUndo']) is bool and type(state['canRedo']) is bool, 'Typed history required')
    integer(state['displaySlot'], 0, 5)
    slots = []
    for b in state['boards']:
        require(type(b) is dict and {'slot', 'host', 'overlays', 'fills', 'notes', 'fixes'} <= b.keys(),
                'Full board/tray/fix state required')
        integer(b['slot'], 0, 5); slots.append(b['slot'])
        require(type(b['fills']) is list and len(b['fills']) == 81, '81 fills required')
        for x in b['fills']: integer(x, -1, 8)
        for key, size in [('notes', 729), ('fixes', 81)]:
            require(type(b[key]) is list and len(b[key]) == size and all(type(x) is bool for x in b[key]),
                    'Complete typed notes/fixes required')
        require(type(b['overlays']) is list, 'Tray overlays required')
    require(len(set(slots)) == len(slots) and state['displaySlot'] in slots, 'Tray identity differs')


def validate_annotation(event, highlight, initial_state):
    require(type(event) is dict and set(event) == {'op', 'frames', 'labels', 'startUs',
        'observedStartUs', 'endUs', 'beforeState', 'observations', 'afterState', 'inputEvents', 'showCalls'},
        'Exact annotation event schema required')
    require(event['op'] == 'lessonHighlight', 'Standalone teaching annotation required')
    require(same({k: event[k] for k in ['frames', 'labels']}, highlight), 'Wrong annotation premise')
    require(same(event['inputEvents'], []), 'Highlight must not claim a UI input or fake click')
    calls = event['showCalls']
    require(type(calls) is list and len(calls) == 1, 'Exactly ONE native show call; no refresh')
    call = calls[0]
    require(type(call) is dict and set(call) == {'timeUs', 'frames', 'labels'} and
            same({k: call[k] for k in ['frames', 'labels']}, highlight), 'Actual show call differs')
    validate_snapshot(initial_state)
    require(same(event['beforeState'], initial_state) and same(event['afterState'], initial_state),
            'Annotation changed full state/history/tray')
    integer(event['startUs'], 0, 3600000000)
    integer(event['observedStartUs'], event['startUs'], 3600000000)
    integer(call['timeUs'], event['startUs'], event['observedStartUs'])
    integer(event['endUs'], event['observedStartUs'] + 1500000, 3600000000)
    rows = event['observations']; require(type(rows) is list and len(rows) >= 2, 'Observed native annotation required')
    last = None
    opaque_start = None; longest = 0
    for row in rows:
        require(type(row) is dict and set(row) == {'frame', 'timeUs', 'frames', 'labels', 'state',
                                                  'pointerDown', 'frameOpacity'},
                'Complete annotation observation required')
        integer(row['frame'], 0, 1000000)
        integer(row['timeUs'], event['observedStartUs'], event['endUs'])
        require(same(row['state'], initial_state), 'Annotation mutated an observed state')
        require(row['pointerDown'] is False and type(row['frameOpacity']) in (int, float)
                and 0 <= row['frameOpacity'] <= 1, 'Typed native opacity without held pointer required')
        if row['frameOpacity'] > 0:
            require(same({k: row[k] for k in ['frames', 'labels']}, highlight), 'Visible annotation differs')
        else:
            require(same({k: row[k] for k in ['frames', 'labels']}, highlight) or
                    same({k: row[k] for k in ['frames', 'labels']}, {'frames': [], 'labels': []}),
                    'Invisible annotation descriptor differs')
        if row['frameOpacity'] == 1:
            if opaque_start is None: opaque_start = row['timeUs']
            longest = max(longest, row['timeUs'] - opaque_start)
        else: opaque_start = None
        if last:
            require(row['frame'] == last['frame'] + 1 and 0 < row['timeUs'] - last['timeUs'] <= 33334,
                    'Annotation observation gap')
        last = row
    require(rows[0]['timeUs'] == event['observedStartUs'] and
            event['endUs'] - rows[-1]['timeUs'] <= 33334 and longest >= 1500000,
            'Whole-window state observations and readable full-opacity annotation >=1500ms required')


def validate_operation_kinds(actions):
    require(type(actions) is list and actions, 'Actual operation list required')
    allowed = {'lessonHighlight', 'copy', 'select', 'place', 'forced', 'overlay', 'strike'}
    require(all(type(a) is dict and a.get('op') in allowed for a in actions),
            'Status/panel cycling or unreviewed operation prohibited')
    require(actions[0]['op'] == 'lessonHighlight', 'Direct premise annotation must precede copies')


def validate_demonstration_operations(actions, plan, targets):
    validate_operation_kinds(actions)
    require(sum(a['op'] == 'lessonHighlight' for a in actions) == 1, 'One opening annotation required')
    expected = []
    for k, branch in enumerate(plan['demonstrationBranches']):
        if k: expected.append({'op': 'select', 'slot': 0})
        expected.append({'op': 'copy', 'source': 0, 'target': k + 1})
        for j, q in enumerate(branch):
            expected.append({'op': 'place' if j == 0 else 'forced', 'slot': k + 1, 'choice': q})
    expected.append({'op': 'select', 'slot': 0})
    expected.extend({'op': 'overlay', 'source': k + 1, 'target': 0}
                    for k in range(len(plan['demonstrationBranches'])))
    expected.extend({'op': 'strike', 'slot': 0, 'choice': q} for q in targets)
    keys = ['op', 'slot', 'source', 'target', 'choice']
    actual = [{k: a[k] for k in keys if k in a} for a in actions[1:]]
    require(same(actual, expected), 'Exact demonstration/copy/forced-tail/overlay/ALL-target order required')


def validate_scenario(scene, plan, certificate):
    """Owning v5 scenario grammar, after original theorem/plan admission.

    No old movie grammar or old certificate branches are consulted here.
    """
    require(type(scene) is dict and set(scene) == {'schema', 'protocol', 'grid', 'style',
        'setup', 'highlight', 'steps', 'expected', 'minimumDurationMs',
        'finalProofHoldMs', 'copyText'}, 'Exact new demonstration scenario required')
    integer(scene['schema'], 1, 1)
    require(scene['protocol'] == ('lesson-experience-v6'if plan.get('profile')in ['turbot-fish','naked-pair','locked-pair','naked-triple',*CELL_CHOICE_V6]else'lesson-experience-v5') and scene['style'] == 'chill',
            'New v5 Chill scenario required')
    require(scene['grid'] == plan['grid'] == certificate['grid'] and
            same(scene['setup'], []), 'Original givens only; no setup')
    require(same(plan['targets'], presentation_targets(certificate,plan['profile'])), 'ALL original targets required')
    require(same(scene['highlight'], plan['highlight']), 'Scenario highlight differs from proved plan')
    integer(scene['minimumDurationMs'], 43500, 3600000)
    integer(scene['finalProofHoldMs'], 3000, 3600000)
    steps = scene['steps']
    require(type(steps) is list and all(type(s) is dict for s in steps), 'Typed new steps required')
    require(sum(s.get('op') == 'lessonHighlight' for s in steps) == 1 and
            steps[0].get('op') == 'lessonHighlight', 'Exactly one FIRST lessonHighlight required')
    require(sum(s.get('op') == 'depart' for s in steps) == 1 and
            steps[-1].get('op') == 'depart', 'Exactly one LAST depart required')
    require(same(steps[0], {'op': 'lessonHighlight',
        **{k: plan['highlight'][k] for k in ['showCount', 'totalWindowMs', 'minimumOpaqueMs']}}),
        'Opening annotation timing differs from plan')
    require(same(steps[-1], {'op': 'depart', 'minimumHoldMs': scene['finalProofHoldMs']}),
            'Departure hold differs from final proof hold')
    # Projection rejects extra steps, but full-key comparison below also rejects
    # hidden input flags or ignored state fields on an otherwise valid step.
    validate_demonstration_operations(steps[:-1], plan, plan['targets'])
    require(all(set(s) <= {'op', 'source', 'target', 'slot', 'choice'} for s in steps[1:-1]),
            'Unreviewed fields on physical demonstration step')
    branches = plan['demonstrationBranches']; count = len(branches) + 1
    expected = {'boards': count, 'initialStatus': 'dilemma',
        'notes': [[i // 9, i % 9, d, False] for i, d in plan['targets']],
        'overlays': [[k + 1, 0] for k in range(len(branches))],
        'slotFills': [[k + 1, i // 9, i % 9, d]
                      for k, branch in enumerate(branches) for i, d in branch],
        'validSlots': list(range(count))}
    require(same(scene['expected'], expected), 'Exact new slots/fills/overlays/ALL target expectations required')
    text = scene['copyText']
    require(type(text) is dict and set(text) == {'intro', 'branches', 'conclusion'} and
            type(text['branches']) is list and len(text['branches']) == len(branches) and
            all(type(s) is str and s.strip() for s in [text['intro'], *text['branches'], text['conclusion']]),
            'Readable per-demonstration copy required')


def validate_native_highlight(action, highlight, initial, initial_fixes, initial_masks):
    """Adapter for Boyle's actual v5 producer shape. Does not certify paint truth."""
    require(action.get('op') == 'lessonHighlight', 'Native annotation operation required')
    for key in ['frames', 'labels']:
        require(same(action[key], highlight[key]), 'Native annotation premise differs')
    for key, expected in [('beforeState', initial), ('afterState', initial),
                          ('beforeFixes', initial_fixes), ('afterFixes', initial_fixes),
                          ('beforeMasks', initial_masks), ('afterMasks', initial_masks)]:
        require(same(action[key], expected), 'Native annotation before/after changed')
    def with_fixes(state):
        combined = copy.deepcopy(state)
        require(set(initial_fixes) == {str(b['slot']) for b in state['boards']}, 'Complete native fixes map required')
        for b in combined['boards']: b['fixes'] = initial_fixes[str(b['slot'])]
        validate_snapshot(combined)
        return combined
    for masks in [initial_masks]:
        require(type(masks) is dict and set(masks) == set(initial_fixes), 'Complete native masks map required')
        for table in masks.values():
            require(type(table) is list and len(table) == 81, '81 actual masks required')
            for value in table: integer(value, 0, 511)
    base = with_fixes(initial); rows = action['samples']; require(type(rows) is list and rows, 'Actual samples required')
    first_time = rows[0]['timeUs']
    integer(first_time, 0, 3600000000)
    integer(action['startUs'], 0, 3600000000)
    calls = action['showCalls']
    require(type(calls) is list and len(calls) == 1, 'Exactly ONE native show call; no refresh')
    integer(calls[0]['timeUs'], action['startUs'], 3600000000)
    require(calls[0]['timeUs'] == action['startUs'], 'First-sample caller requires synchronous start/show')
    require(0 <= first_time - action['startUs'] <= 33334 and
            0 <= first_time - calls[0]['timeUs'] <= 33334,
            'First actual annotation sample must follow start/show within one 30fps frame')
    observations = []; opaque = []
    for row in rows:
        require(same(row['state'], initial) and same(row['fixes'], initial_fixes)
                and same(row['candidateMasks'], initial_masks), 'Native per-frame Core/fixes/masks changed')
        require(type(row['labelsInFlight']) is bool, 'Actual labels-in-flight observation required')
        opacity = row['frameOpacity']
        require(type(opacity) in (int, float) and 0 <= opacity <= 1, 'Typed native opacity required')
        if opacity == 1 and row['labelsInFlight']: opaque.append(row['timeUs'])
        observations.append({'frame': row['frame'], 'timeUs': row['timeUs'],
            'frames': row['stopFrames'], 'labels': row['stopLabels'],
            'pointerDown': row['pointerDown'], 'frameOpacity': opacity if row['labelsInFlight'] else 0,
            'state': with_fixes(row['state'])})
    require(opaque and action['opaqueStartUs'] == opaque[0] and action['opaqueEndUs'] == opaque[-1],
            'Declared readable interval differs from actual full-opacity samples')
    validate_annotation({'op': 'lessonHighlight', 'frames': action['frames'], 'labels': action['labels'],
        'startUs': action['startUs'], 'endUs': action['endUs'], 'observedStartUs': rows[0]['timeUs'],
        'beforeState': base, 'afterState': base, 'observations': observations,
        'showCalls': action['showCalls'], 'inputEvents': action.get('inputEvents', [])},
        {k: highlight[k] for k in ['frames', 'labels']}, base)
    require(action['endUs'] - action['startUs'] >= highlight['totalWindowMs'] * 1000,
            'Total normal annotation window shortened')


def validate_pacing(actions, duration_ms, departure, scenario):
    previous = 0
    for a in actions:
        integer(a['startUs'], previous, 3600000000)
        integer(a['endUs'], a['startUs'] + 1, 3600000000)
        previous = a['endUs']
    integer(duration_ms, scenario['minimumDurationMs'], 3600000)
    integer(departure['startUs'], previous, duration_ms * 1000)
    integer(departure['hiddenUs'], departure['startUs'], duration_ms * 1000)
    require(departure['pointerDown'] is False and departure['coreStateUnchanged'] is True and
            duration_ms * 1000 - departure['hiddenUs'] >= scenario['finalProofHoldMs'] * 1000,
            'Final unobscured proof hold shortened or departure changed Core')


def _naked_pair_document(document, certificate_bytes, *, proof, position, share_grid):
    """Exact Naked Pair chapter ABI; document digest is canonical JSON, not file SHA."""
    require(type(document) is dict and set(document) == {'schema', 'protocol', 'profile',
        'slug', 'index', 'grid', 'shareURL', 'targets', 'techniqueDigits', 'highlight',
        'demonstrationBranches', 'coverage', 'theoremCertificateSHA256', 'qualification'},
        'Exact Naked Pair chapter document required')
    require(type(certificate_bytes) is bytes, 'Original certificate bytes required')
    e = json.loads(certificate_bytes)
    require(hashlib.sha256(canonical(e).encode('utf-8')).hexdigest() ==
            document['theoremCertificateSHA256'], 'Original canonical certificate differs')
    require(document['protocol'] == 'lesson-experience-v6' and
            document['slug'] == document['profile'] and document['profile'] == 'naked-pair', 'Trusted route differs')
    integer(document['index'], 1, 3)
    require(e.get('id') == f"example-{document['index']}", 'Certificate example identity differs')
    for key in ['grid', 'shareURL', 'targets']:
        require(same(document[key], e[key]), 'Original puzzle/share/ALL targets differ')
    require(share_grid(e['shareURL']) == e['grid'], 'Actual original share codec differs')
    proof(document['profile'], e)
    h = document['highlight']
    require(type(h) is dict and set(h) == {'kind', 'mechanism', 'frames', 'labels',
        'minimumOpaqueMs', 'showCount', 'totalWindowMs', 'provenance'}, 'Exact highlight ABI required')
    require(h['kind'] == 'lessonHighlight' and h['mechanism'] == 'RevealRun.show/RevealPainter',
            'Actual native annotation mechanism required')
    integer(h['showCount'], 1, 1); integer(h['totalWindowMs'], 2000, 2000)
    integer(h['minimumOpaqueMs'], 1500, 1500)
    require(h['provenance'] == 'proof-derived lesson annotation; no user gesture or state-derived overlay fabrication',
            'Truthful annotation provenance required')
    plan = {k: document[k] for k in ['schema', 'profile', 'techniqueDigits',
                                    'demonstrationBranches', 'coverage']}
    plan['highlight'] = {k: h[k] for k in ['frames', 'labels']}
    # Original owning theorem already ran above, before presentation checks.
    return validate_plan(e, plan, proof=lambda slug, original: None, position=position)


def _locked_pair_document(document, certificate_bytes, *, proof, position, share_grid):
    """Exact Locked Pair chapter ABI; document digest is canonical JSON, not file SHA."""
    require(type(document) is dict and set(document) == {'schema', 'protocol', 'profile',
        'slug', 'index', 'grid', 'shareURL', 'targets', 'techniqueDigits', 'highlight',
        'demonstrationBranches', 'coverage', 'theoremCertificateSHA256', 'qualification'},
        'Exact Locked Pair chapter document required')
    require(type(certificate_bytes) is bytes, 'Original certificate bytes required')
    e = json.loads(certificate_bytes)
    require(hashlib.sha256(canonical(e).encode('utf-8')).hexdigest() ==
            document['theoremCertificateSHA256'], 'Original canonical certificate differs')
    require(document['protocol'] == 'lesson-experience-v6' and
            document['slug'] == document['profile'] and document['profile'] in ('locked-pair','naked-triple',*CELL_CHOICE_V6), 'Trusted route differs')
    integer(document['index'], 1, 3)
    require(e.get('id') == f"example-{document['index']}", 'Certificate example identity differs')
    for key in ['grid', 'shareURL', 'targets']:
        require(same(document[key], e[key]), 'Original puzzle/share/ALL targets differ')
    require(share_grid(e['shareURL']) == e['grid'], 'Actual original share codec differs')
    proof(document['profile'], e)
    h = document['highlight']
    require(type(h) is dict and set(h) == {'kind', 'mechanism', 'frames', 'labels',
        'minimumOpaqueMs', 'showCount', 'totalWindowMs', 'provenance'}, 'Exact highlight ABI required')
    require(h['kind'] == 'lessonHighlight' and h['mechanism'] == 'RevealRun.show/RevealPainter',
            'Actual native annotation mechanism required')
    integer(h['showCount'], 1, 1); integer(h['totalWindowMs'], 2000, 2000)
    integer(h['minimumOpaqueMs'], 1500, 1500)
    require(h['provenance'] == 'proof-derived lesson annotation; no user gesture or state-derived overlay fabrication',
            'Truthful annotation provenance required')
    plan = {k: document[k] for k in ['schema', 'profile', 'techniqueDigits',
                                    'demonstrationBranches', 'coverage']}
    plan['highlight'] = {k: h[k] for k in ['frames', 'labels']}
    # Original owning theorem already ran above, before presentation checks.
    return validate_plan(e, plan, proof=lambda slug, original: None, position=position)
