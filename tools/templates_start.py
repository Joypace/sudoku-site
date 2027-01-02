"""Finish earlier published methods before a Templates example starts."""
import json
import time
import importlib.util
from pathlib import Path
_spec = importlib.util.spec_from_file_location('template_prior_nets', Path(__file__).with_name('forcing_net_start.py'))
nets = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nets)

canonical = lambda x: json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)


def ordinary(g, cs, *, v, deadline):
    return v._expert_prior.deductions(g, cs, unique=True, include_x=True,
                                     include_xy=True, include_aic=True,
                                     include_grouped=True, include_als=True,
                                     deadline=deadline)


def next_rule(g, cs, *, v, deadline):
    b = v._intermediate
    q = v._alsxy_quality
    found = next(ordinary(g, cs, v=v, deadline=deadline), None)
    if found:
        return v._expert_prior.ordinary.observed_witness(g, cs, found)
    w = q.earlier_als_xz(cs, [(i, d) for i in sorted(cs) for d in sorted(cs[i])], base=b)
    if w is None:
        w = v._death_start.shorter_three(cs, base=b, quality=q, deadline=deadline)
    if w is None:
        w = v._death_four.earlier(cs, base=b, quality=q, deadline=deadline)
    if w is not None:
        tech = 'als-chain' if w.get('kind') == 'general-four-als-chain' else w['technique']
        return {'technique': tech, 'completeALSProof': w, 'eliminations': [w['target']]}
    w = v._forcing_prior.death(cs, b=b, quality=q, proof=v._death, deadline=deadline)
    if w is not None:
        return w
    w = v._net_chains.earlier(cs, b=b, deadline=deadline)
    if w is not None:
        target = v._net_chains.prove(w, cs, b=b)
        return {'technique': 'forcing-chain', 'completeForcingProof': w,
                'eliminations': [list(target)]}
    w = nets.earlier(g, cs, b=b, warning=v._alsxy.warning_state, deadline=deadline)
    if w is not None:
        return {'technique': 'forcing-net', 'completeNetProof': w,
                'eliminations': [w['target']]}
    return None


def apply(step, g, cs, *, v, deadline):
    b = v._intermediate
    q = v._alsxy_quality
    b._require(type(step) is dict and 'placement' not in step, 'No hidden starting placement')
    if 'completeALSProof' in step:
        w = step['completeALSProof']
        tech = 'als-chain' if w.get('kind') == 'general-four-als-chain' else w['technique']
        b._require(set(step) == {'technique', 'completeALSProof', 'eliminations'}
                   and step['technique'] == tech and step['eliminations'] == [w['target']],
                   'Exact earlier ALS removal')
        if tech == 'als-chain':
            v._death_four.prove(w, cs, base=b, quality=q, group_check=v._death_start.group)
        else:
            v._death_start.complete_proof(w, cs, base=b, quality=q)
    elif 'completeForcingProof' in step:
        b._require(set(step) == {'technique', 'completeForcingProof', 'eliminations'}
                   and step['technique'] == 'forcing-chain', 'Exact earlier chain')
        target = v._net_chains.prove(step['completeForcingProof'], cs, b=b)
        b._require(canonical(step['eliminations']) == canonical([list(target)]), 'Actual earlier chain result')
    elif 'completeNetProof' in step:
        b._require(set(step) == {'technique', 'completeNetProof', 'eliminations'}
                   and step['technique'] == 'forcing-net', 'Exact earlier net')
        target = nets.prove(step['completeNetProof'], g, cs, b=b, warning=v._alsxy.warning_state)
        b._require(canonical(step['eliminations']) == canonical([list(target)]), 'Actual earlier net result')
    elif step.get('technique') == 'death-blossom':
        b._require(set(step) == {'technique', 'pattern', 'eliminations'}, 'Exact earlier Death Blossom')
        targets = v._death.derive(step['pattern'], cs, base=b, quality=q)
        b._require(step['eliminations'] == [list(p) for p in sorted(targets)], 'Complete earlier blossom result')
    else:
        w = next((w for w in ordinary(g, cs, v=v, deadline=deadline)
                  if canonical(v._expert_prior.ordinary.observed_witness(g, cs, w)) == canonical(step)), None)
        b._require(w is not None, 'Unproved earlier deduction')
        v._expert_prior.ordinary.apply_deduction(g, cs, w)
        return
    for raw in step['eliminations']:
        i, d = b._choice(raw)
        b._require(d in cs.get(i, ()), 'Only remove a present note')
        cs[i].remove(d)



def position(e, *, v):
    b = v._intermediate
    g = list(map(int, e['grid']))
    cs = {i: set(ds) for i, ds in b._candidates(g).items()}
    deadline = time.monotonic() + 90
    raw = e['startingCleanup']
    b._require(type(raw) is list and len(raw) <= 64, 'Bounded exact earlier note deductions')
    for step in raw:
        b._consistent(g, cs)
        apply(step, g, cs, v=v, deadline=deadline)
    b._consistent(g, cs)
    b._require(not b._forced(g, cs), 'Start at zero-single Dilemma')
    b._require(next_rule(g, cs, v=v, deadline=deadline) is None, 'An earlier published method remains')
    v.unique_solution(e['grid'])
    return g, cs
