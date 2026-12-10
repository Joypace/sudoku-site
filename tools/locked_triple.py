"""A proper three-cell naked subset reserves its shared line and box."""
def validate_pattern(example, base, require):
    grid = list(map(int, example['grid']))
    candidates = base._candidates(grid)
    pattern = example['pattern']
    kind = pattern['unit']
    require(kind in ['row', 'column'], 'Locked Triple needs a line and box')
    line = base._unit(pattern)
    box = base._integer(pattern['boxIndex'], 9, 'box index')
    block = base.UNITS[18+box]
    cells = base._cells(pattern['cells'], 3)
    digits = base._digits(pattern['digits'], 3)
    require(set(cells) <= line & block, 'All Locked Triple cells must share both houses')
    from itertools import combinations
    require(all(len(candidates.get(a, set()) | candidates.get(b, set())) > 2
                for a, b in combinations(cells, 2)), 'Use a proper triple without a contained naked pair')
    targets = {(i, d) for i in (line | block)-set(cells) for d in digits & candidates.get(i, set())}
    claimed = [base._choice(q) for q in example['targets']]
    require(len(claimed) == len(set(claimed)) and set(claimed) == targets,
            'Locked Triple removes all and only eliminations in both houses')
    require(any(i in line-block for i, _ in targets) and any(i in block-line for i, _ in targets),
            'These teaching examples must demonstrate both houses outside the intersection')
    labels = base._labels(candidates, cells)
    frames = {base._frame(kind, pattern['unitIndex']), base._frame('box', box)}
    base._appearance(example['frames'], frames, 4, 'Locked Triple reveal frames')
    base._appearance(example['labels'], labels, 3, 'Locked Triple reveal labels')
    if 'branchCoverage' in example:
        # Exhaust the reserved subset's places for one digit, not a cell's values.
        base._consistent(grid, candidates)
        require(not base._forced(grid, candidates), 'Intermediate root must have zero singles')
        require(all(2 <= len(candidates.get(i, ())) <= 3 for i in cells)
                and set().union(*(candidates[i] for i in cells)) == digits,
                'Locked Triple must contain exactly three digits')
        cover = example['branchCoverage']
        require(type(cover) is dict and set(cover) == {'kind', 'digit', 'positions'},
                'Exact reserved triple coverage required')
        digit = base._integer(cover['digit'], 10, 'focus digit', 1)
        places = sorted(i for i in cells if digit in candidates[i])
        require(cover['kind'] == 'reserved-triple-focus-placements' and digit in digits
                and 2 <= len(places) <= 3 and any(d == digit for i, d in targets)
                and type(cover['positions']) is list
                and all(type(i) is int for i in cover['positions'])
                and cover['positions'] == places, 'Every reserved focus place required')
        branches = example['branches']
        require(type(branches) is list and len(branches) == len(places)
                and all(type(b) is list and 1 <= len(b) <= 3 for b in branches),
                'Every focus place needs one bounded branch')
        require([base._choice(b[0]) for b in branches] == [(i, digit) for i in places],
                'Every copy must FIRST fill its focus digit')
        for branch in branches:
            state = grid.copy(); current = candidates; filled = set()
            for n, raw in enumerate(branch):
                i, d = base._choice(raw)
                require(i in cells and d in digits and i not in filled
                        and d in current.get(i, ()), 'Available named triple fill required')
                if n:
                    require((i, d) in base._forced(state, current), 'Only first fill may be a guess')
                    require(not all(state[j] != v and v not in current.get(j, ())
                                    for j, v in targets), 'No post-goal fill allowed')
                filled.add(i); state[i] = d; current = base._candidates(state)
                base._consistent(state, current)
            require(all(state[i] != d and d not in current.get(i, ()) for i, d in targets),
                    'Every full target must be excluded in every focus case')
        return
    # Keep the existing zero-single, complete-subset and one-guess/forced-only
    # branch specification for each complete house, without duplicating it.
    for unit_kind, number, unit in [(kind, pattern['unitIndex'], line), ('box', box, block)]:
        base.validate_pattern('naked-triple', {**example, 'slug': 'naked-triple',
            'pattern': {**pattern, 'unit': unit_kind, 'unitIndex': number},
            'targets': [[i, d] for i, d in sorted(targets) if i in unit],
            'frames': [list(base._frame(unit_kind, number))]})
