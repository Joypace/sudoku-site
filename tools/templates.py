"""All 46,656 single-digit arrangements, with exact current-note filtering."""
from functools import lru_cache
from itertools import permutations
import json


@lru_cache(maxsize=1)
def universe():
    return tuple(tuple(9*r+c for r,c in enumerate(cols))
                 for cols in permutations(range(9))
                 if all(len({cols[r]//3 for r in range(start,start+3)})==3
                        for start in (0,3,6)))


def surviving(g, cs, digit):
    fixed = {i for i,d in enumerate(g) if d == digit}
    allowed = fixed | {i for i,ds in cs.items() if digit in ds}
    return [list(t) for t in universe() if fixed <= set(t) <= allowed]


def conclusions(g, cs, digit, patterns):
    union = set().union(*map(set, patterns))
    common = set.intersection(*map(set, patterns))
    return ([[i,digit] for i,ds in sorted(cs.items()) if digit in ds and i not in union],
            [[i,digit] for i in sorted(cs) if i in common])


def validate(e, *, context, starting):
    b = context._intermediate
    b._require(e.get('slug') == 'templates' and type(e.get('grid')) is str
               and len(e['grid']) == 81 and set(e['grid']) <= set('0123456789'),
               'Exact Templates starting grid')
    digit = b._integer(e['digit'],10,'template digit',1)
    g,cs = starting.position(e,v=context)
    patterns = surviving(g,cs,digit)
    b._require(len(universe()) == 46656 and patterns, 'All empty-grid templates and at least one survivor')
    b._require(e['templates'] == patterns, 'Every surviving template, in complete order; no selected samples')
    removals,placements = conclusions(g,cs,digit,patterns)
    b._require(removals and e['targets'] == removals and e['placements'] == placements,
               'All and only absent-note removals and common positions')
    b._require(digit != 5, 'The actual note-strike gesture cannot draw 5')
    removed = {tuple(q) for step in e['startingCleanup'] for q in step['eliminations']}
    for name,extra in [('initial',set()),('final',set(map(tuple,removals)))]:
        board = context._forcing.expected_board(g,removed,g,removed|extra,v=context)
        expected = {'boards':[{'slot':0,**board}],'boardCount':1,
                    'canUndo':bool(removed|extra),'canRedo':False,'redo':None,'displaySlot':0}
        b._require(json.dumps(e['coreCheckpoints'][name],sort_keys=True)==json.dumps(expected,sort_keys=True),
                   'Exact full Core state, history, notes, fills and all warnings')
        b._require(board['valid'] and all(x == 0 for x in board['warnings'].values()),
                   'No additional Core warning during template teaching')
    return g,cs,patterns
