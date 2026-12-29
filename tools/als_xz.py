"""Singly linked ALS-XZ and its conditional locked-group copies."""
from itertools import product
import re


def _matching(cells, candidates):
    return any(len(set(values)) == len(cells)
               for values in product(*(candidates[i] for i in cells)))


def derive(pattern, candidates, *, base):
    b = base
    b._require(type(pattern) is dict and set(pattern) == {'kind', 'A', 'B', 'x', 'z', 'rccUnit'}
               and pattern['kind'] == 'als-xz-single-linked', 'Exact singly linked ALS-XZ fields required')
    groups = []
    for key in ('A', 'B'):
        group = pattern[key]
        b._require(type(group) is dict and set(group) == {'unit', 'unitIndex', 'cells', 'digits'},
                   'Declare the complete group and its unit')
        cells = b._cells(group['cells'])
        b._require(2 <= len(cells) <= 4 and cells == sorted(cells)
                   and set(cells) <= b._unit(group) and all(i in candidates for i in cells),
                   'Two to four live cells in the named unit required')
        digits = b._digits(group['digits'], len(cells) + 1)
        b._require(digits == set().union(*(candidates[i] for i in cells))
                   and _matching(cells, candidates), 'Every group needs one extra actual digit and a valid assignment')
        groups.append((set(cells), digits))
    (a, ad), (c, cd) = groups
    b._require(not a & c, 'This teaching profile uses disjoint groups')
    x = b._integer(pattern['x'], 10, 'shared restricted digit', 1)
    z = b._integer(pattern['z'], 10, 'elimination digit', 1)
    b._require(x != z and ad & cd == {x, z}, 'Declare the two distinct common digits')
    positions = lambda cells, d: {i for i in cells if d in candidates[i]}
    ax, cx = positions(a, x), positions(c, x)
    az, cz = positions(a, z), positions(c, z)
    b._require(all(j in b.PEERS[i] for i in ax for j in cx), 'All shared-digit places across the groups must see each other')
    b._require(not all(j in b.PEERS[i] for i in az for j in cz), 'Doubly linked groups need their own teaching contract')
    unit = pattern['rccUnit']
    b._require(type(unit) is dict and set(unit) == {'unit', 'unitIndex'}
               and unit['unit'] in ('row', 'column'), 'One complete row or column supplies the copies')
    places = b._live(candidates, b._unit(unit), x)
    b._require(2 <= len(places) <= 4 and places == ax | cx,
               'Copies must exhaust every actual shared-digit place in their unit')
    targets = {(i, z) for i in set.intersection(*(set(b.PEERS[j]) for j in az | cz)) - a - c
               if z in candidates.get(i, ())}
    b._require(targets, 'ALS-XZ must remove an actual outside note')
    named = sorted(a | c)
    frames = b._cell_frames(named) | {b._frame(unit['unit'], unit['unitIndex'])}
    for group in (pattern['A'], pattern['B']):
        frames.add(b._frame(group['unit'], group['unitIndex']))
    return targets, frames, b._labels(candidates, named), sorted(places)



def starting_position(example, *, base, technique="als-xz"):
    """Prove pre-start note cleanup, then require an earlier-rule fixed point."""
    import importlib.util, json, time
    from pathlib import Path
    b = base
    b._require(technique in ('als-xz','als-xy-wing'), 'Trusted prepared-start technique required')
    grid = list(map(int, example['grid']))
    candidates = {i: set(ds) for i, ds in b._candidates(grid).items()}
    raw = example.get('startingCleanup')
    b._require(type(raw) is list and (1 if technique == 'als-xz' else 0) <= len(raw) <= 32,
               'Explain and prove the note cleanup before the example starts')
    spec = importlib.util.spec_from_file_location('_als_prior_start', Path(__file__).with_name('expert_prerequisites.py'))
    prior = importlib.util.module_from_spec(spec); spec.loader.exec_module(prior)
    catalogue = json.loads((Path(__file__).parents[1] / 'learn/curriculum.json').read_bytes())
    rank = {q['slug']: n for n, q in enumerate(catalogue['techniques'])}
    deadline = time.monotonic() + 30
    def earlier():
        return [w for w in prior.deductions(grid, candidates, unique=True,
            include_x=True, include_xy=True, include_aic=True, include_grouped=True,
            include_als=(technique == 'als-xy-wing'),
            deadline=deadline) if rank[w['technique']] < rank[technique]]
    encode = lambda value: json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)
    for declared in raw:
        b._require(type(declared) is dict and 'placement' not in declared,
                   'Pre-start cleanup may remove proved notes, never hide a fill')
        matches = [w for w in earlier()
                   if encode(prior.ordinary.observed_witness(grid, candidates, w)) == encode(declared)]
        b._require(len(matches) == 1, 'Every starting-note change needs its actual earlier-rule proof')
        prior.ordinary.apply_deduction(grid, candidates, matches[0])
    b._require(not earlier(), 'Finish easier note cleanup before teaching ALS-XZ')
    b._require(not b._forced(grid, candidates), 'Prepared example must start at Dilemma')
    return grid, candidates


def starting_setup(example):
    return [{'id': 'DELETE_NOTE', 'choice': {'row': i // 9, 'col': i % 9, 'label': d - 1}, 'slot': 0}
            for step in example['startingCleanup'] for i, d in step['eliminations']]


def validate(example, *, base):
    b = base
    b._require(type(example) is dict and example.get('slug') == 'als-xz'
               and type(example.get('grid')) is str and re.fullmatch('[0-9]{81}', example['grid']),
               'Exact ALS-XZ namespace and starting grid required')
    grid, candidates = starting_position(example, base=b)
    b._consistent(grid, candidates)
    b._require(not b._forced(grid, candidates), 'Start at zero singles')
    p = example['pattern']
    targets, frames, labels, places = derive(p, candidates, base=b)
    b._require(example['targets'] == [list(q) for q in sorted(targets)], 'Keep all actual common-peer targets')
    b._appearance(example['frames'], frames, 4, 'ALS-XZ frames')
    b._appearance(example['labels'], labels, 3, 'ALS-XZ notes')
    x = p['x']
    choices = [[i, x] for i in places]
    root = {'kind': 'unit-digit', **p['rccUnit'], 'digit': x, 'choices': choices}
    b._require(example['branches'] == [[q] for q in choices]
               and example['branchCoverage'] == {'kind': 'constraint-choice-set', 'constraint': root},
               'Each copy places the shared digit once; exhaust its named unit')
    outcomes = []
    for cell in places:
        state = grid.copy()
        state[cell] = x
        now = {i: set(ds) & candidates[i] for i, ds in b._candidates(state).items()}
        b._consistent(state, now)
        losing = 'B' if cell in p['A']['cells'] else 'A'
        group = p[losing]
        cells = group['cells']
        union = set().union(*(now[i] for i in cells))
        b._require(union == set(group['digits']) - {x} and len(union) == len(cells)
                   and _matching(cells, now), 'The other group must actually become locked')
        for i, d in sorted(targets):
            b._require(d in now.get(i, ()) and all(i in b.PEERS[j] for j in cells if d in now[j]),
                       'Every copied note strike must follow from that locked group')
            now[i].remove(d)
            b._consistent(state, now)
        outcomes.append({'kind': 'valid', 'lockedGroup': losing, 'lockedCells': cells,
                         'lockedDigits': sorted(union), 'provedNoteRemovals': [list(q) for q in sorted(targets)]})
    b._require(example['branchOutcomes'] == outcomes, 'Declare each actual locked-group result')
    b._require(all(d != 5 and not (i % 9 == 0 and d in (1, 4, 7))
                   and not (i % 9 == 8 and d in (3, 6, 9)) for i, d in choices + example['targets']),
               'Unsupported guess or strike direction')


def validate_checkpoints(example, *, base):
    """Check every board's fills, raw note mask, warnings and copied-board structure."""
    b = base
    count = len(example['branches'])
    states = example.get('coreCheckpoints')
    names = ['initial', *[f'copy-{n}-result' for n in range(1, count + 1)], 'final']
    b._require(type(states) is dict and set(states) == set(names), 'Complete actual Core checkpoints required')
    original, starting = starting_position(example, base=b)
    pre_removed = {tuple(q) for step in example['startingCleanup'] for q in step['eliminations']}
    targets = set(map(tuple, example['targets']))
    for name in names:
        done = count if name == 'final' else 0 if name == 'initial' else int(name.split('-')[1])
        state = states[name]
        b._require(type(state) is dict and type(state.get('boardCount')) is int and state['boardCount'] == done + 1
                   and type(state.get('displaySlot')) is int and state['displaySlot'] == (0 if name in ('initial', 'final') else done)
                   and state.get('canUndo') is True
                   and state.get('canRedo') is False and state.get('redo') is None,
                   'Checkpoint must preserve the actual copy count, selection and history')
        boards = state.get('boards')
        b._require(type(boards) is list and len(boards) == done + 1
                   and [board.get('slot') for board in boards] == list(range(done + 1)),
                   'Checkpoint must include every occupied board once')
        for slot, board in enumerate(boards):
            grid = original.copy()
            if slot:
                i, d = example['branches'][slot - 1][0]
                grid[i] = d
            excluded = pre_removed | (targets if slot or name == 'final' else set())
            b._require(type(board.get('fills')) is list and all(type(d) is int for d in board['fills'])
                       and board['fills'] == [d - 1 for d in grid], 'No hidden fill in a Core checkpoint')
            expected_notes = [(i, d) not in excluded for i in range(81) for d in range(1, 10)]
            b._require(type(board.get('notes')) is list and all(type(d) is bool for d in board['notes'])
                       and board['notes'] == expected_notes, 'No hidden note restriction in a Core checkpoint')
            if 'fixes' in board:
                b._require(board['fixes'] == [bool(d) for d in original], 'Only the actual starting givens may be fixed')
            cs = {i: set(ds) - {d for j, d in excluded if j == i} for i, ds in b._candidates(grid).items()}
            b._consistent(grid, cs)
            singles = len(b._forced(grid, cs))
            b._require(board.get('valid') is True and type(board.get('singles')) is int
                       and board['singles'] == singles and board.get('status') == ('definite' if singles else 'dilemma'),
                       'Checkpoint status and forced choices must match its actual notes')
            warning_names = ['starving', 'crowded', 'uniqueness', 'conflict', 'warningCells', 'conflictGroups']
            warnings = board.get('warnings')
            b._require(type(warnings) is dict and set(warnings) == set(warning_names)
                       and all(type(warnings[key]) is int and warnings[key] == 0 for key in warning_names)
                       and all(board.get(key) == [] for key in ('crowdedConstraints', 'starvingConstraints', 'uniquenessGroups')),
                       'Every copied-board warning must be checked and absent')
            final = name == 'final'
            b._require(board.get('host') == (0 if final and slot else None), 'Unexpected copied-board host')
            overlays = board.get('overlays')
            b._require(type(overlays) is list and all(type(slot) is int for slot in overlays)
                       and sorted(overlays) == (list(range(1, count + 1)) if final and slot == 0 else []),
                       'Unexpected copied-board overlay')


def earlier_deductions(candidates, *, base, deadline):
    """The published mathematical profile, without gesture or valid-copy filters."""
    from itertools import combinations
    import time

    b = base

    def check_time():
        if time.monotonic() > deadline:
            raise TimeoutError('Earlier ALS-XZ enumeration deadline; no qualification')

    def groups(unit):
        cells = sorted(set(unit) & candidates.keys())
        result = []
        for size in range(2, min(4, len(cells)) + 1):
            for chosen in combinations(cells, size):
                check_time()
                digits = set().union(*(candidates[i] for i in chosen))
                if len(digits) == size + 1 and _matching(chosen, candidates):
                    result.append((list(chosen), digits))
        return result

    lines = [groups(unit) for unit in b.UNITS[:18]]
    boxes = [groups(unit) for unit in b.UNITS[18:]]
    seen = set()
    for line_index, line in enumerate(b.UNITS[:18]):
        for box_index, box in enumerate(b.UNITS[18:]):
            check_time()
            for x in range(1, 10):
                places = b._live(candidates, line, x)
                inside, outside = places & box, places - box
                if not inside or not outside or not 2 <= len(places) <= 4:
                    continue
                left = [(cells, digits) for cells, digits in lines[line_index]
                        if x in digits and not set(cells) & box
                        and b._live(candidates, cells, x) == outside]
                right = [(cells, digits) for cells, digits in boxes[box_index]
                         if x in digits and b._live(candidates, cells, x) == inside]
                for a, ad in left:
                    for c, cd in right:
                        check_time()
                        common = ad & cd
                        if len(common) != 2:
                            continue
                        z = next(iter(common - {x}))
                        unit = {'unit': 'row' if line_index < 9 else 'column', 'unitIndex': line_index % 9}
                        pattern = {'kind': 'als-xz-single-linked',
                                   'A': {**unit, 'cells': a, 'digits': sorted(ad)},
                                   'B': {'unit': 'box', 'unitIndex': box_index, 'cells': c, 'digits': sorted(cd)},
                                   'x': x, 'z': z, 'rccUnit': unit}
                        try:
                            targets, _, _, _ = derive(pattern, candidates, base=b)
                        except ValueError:
                            continue
                        key = tuple(sorted(targets))
                        if key not in seen:
                            seen.add(key)
                            yield {'pattern': pattern, 'targets': targets}
