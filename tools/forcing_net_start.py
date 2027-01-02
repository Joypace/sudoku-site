"""Earlier forced propagation, with every assumption and forced move retained."""
import time


def current(g, cs, *, b):
    return {i: set(ds) & cs[i] for i, ds in b._candidates(g).items()}


def closure(g, cs, start, *, b, warning, deadline):
    state = g.copy()
    steps = [list(start)]
    i, d = start
    assert d in cs.get(i, ())
    state[i] = d
    while True:
        if time.monotonic() > deadline:
            raise TimeoutError('Earlier Forcing Net deadline')
        now = current(state, cs, b=b)
        w = warning(state, now, base=b)
        if w['starving'] or w['crowded']:
            return {'steps': steps, 'warning': w}, state, now
        forced = sorted(b._forced(state, now))
        if not forced:
            return {'steps': steps, 'warning': w}, state, now
        i, d = forced[0]
        state[i] = d
        steps.append([i, d])


def prove(witness, g, cs, *, b, warning):
    b._require(type(witness) is dict and set(witness) == {'kind', 'group', 'cases', 'target'},
               'Exact earlier propagation certificate')
    target = b._choice(witness['target'])
    b._require(target[1] in cs.get(target[0], ()), 'A live earlier removal')
    group = witness['group']
    if group.get('kind') == 'cell':
        b._require(set(group) == {'kind', 'cell'} and type(group['cell']) is int and group['cell'] in cs,
                   'A real original cell')
        starts = [[group['cell'], d] for d in sorted(cs[group['cell']])]
    else:
        b._require(set(group) == {'kind', 'unit', 'digit'} and group['kind'] == 'unit',
                   'An original unit-digit group')
        n = b._integer(group['unit'], 27, 'unit')
        d = b._integer(group['digit'], 10, 'digit', 1)
        starts = [[i, d] for i in sorted(b.UNITS[n]) if d in cs.get(i, ())]
    cases = witness['cases']
    b._require(type(cases) is list and cases, 'Retained cases required')
    if witness['kind'] == 'contradiction':
        b._require(len(cases) == 1 and cases[0]['steps'][0] == list(target)
                   and list(target) in starts, 'Directly reject the stated original note')
    else:
        b._require(witness['kind'] == 'all-starts' and len(starts) >= 2
                   and [c['steps'][0] for c in cases] == starts,
                   'Every original alternative in exact order')
    for case in cases:
        b._require(set(case) == {'steps', 'warning'} and type(case['steps']) is list
                   and 1 <= len(case['steps']) <= 81, 'Explicit finite propagation path')
        state = g.copy()
        for k, raw in enumerate(case['steps']):
            i, d = b._choice(raw)
            now = current(state, cs, b=b)
            before = warning(state, now, base=b)
            b._require(not before['starving'] and not before['crowded'] and d in now.get(i, ()),
                       'No move after a warning or unavailable note')
            b._require(k == 0 or (i, d) in b._forced(state, now),
                       'Every later propagation fill is forced')
            state[i] = d
        now = current(state, cs, b=b)
        observed = warning(state, now, base=b)
        b._require(observed == case['warning'], 'Exact mathematical warning state')
        bad = bool(observed['starving'] or observed['crowded'])
        if witness['kind'] == 'contradiction':
            b._require(bad, 'A contradiction must actually fail')
        elif not bad:
            i, d = target
            b._require(state[i] != d and d not in now.get(i, ()),
                       'Every possible case removes the original target')
    return target


def earlier(g, cs, *, b, warning, deadline):
    groups = [({'kind': 'cell', 'cell': i}, [[i, d] for d in sorted(cs[i])])
              for i in sorted(cs) if 2 <= len(cs[i]) <= 4]
    for n, unit in enumerate(b.UNITS):
        for d in range(1, 10):
            starts = [[i, d] for i in sorted(unit) if d in cs.get(i, ())]
            if 2 <= len(starts) <= 4:
                groups.append(({'kind': 'unit', 'unit': n, 'digit': d}, starts))
    cache = {}
    for group, starts in groups:
        cases = []
        removed = None
        for start in starts:
            key = tuple(start)
            if key not in cache:
                cache[key] = closure(g, cs, start, b=b, warning=warning, deadline=deadline)
            case, state, now = cache[key]
            if case['warning']['starving'] or case['warning']['crowded']:
                w = {'kind': 'contradiction', 'group': group, 'cases': [case], 'target': start}
                prove(w, g, cs, b=b, warning=warning)
                return w
            excluded = {(i, d) for i in cs for d in cs[i]
                        if state[i] != d and d not in now.get(i, ())}
            removed = excluded if removed is None else removed & excluded
            cases.append(case)
        if removed:
            w = {'kind': 'all-starts', 'group': group, 'cases': cases, 'target': list(min(removed))}
            prove(w, g, cs, b=b, warning=warning)
            return w
    return None
