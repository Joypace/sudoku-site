"""Copies demonstrate the loss of one digit and the resulting locked group."""
import json


def build(example, number, *, base, motion, events=None):
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location('_als_story_position', Path(__file__).with_name('als_xz.py'))
    proof = importlib.util.module_from_spec(spec); spec.loader.exec_module(proof)
    p = example['pattern']
    x, z = p['x'], p['z']
    m = motion.Motion()
    m.now = 500
    m.cue('The lit notes form two groups. Each group has one more number than it has cells.',
          motion.BOARD, 3600, mark=False)
    if events is None:
        events = []
    events.append({'op': 'inspect', 'checkpointLabel': 'initial', 'time': 2500})
    for key in ('A', 'B'):
        group = p[key]
        digits = ', '.join(map(str, group['digits']))
        m.cue(f"Group {key}: {len(group['cells'])} cells, with {digits} between them.",
              motion.group(group['cells']), 3200)
    m.cue(f'{x} cannot go in both groups: its places see each other.',
          motion.group(sorted({q[0] for branch in example['branches'] for q in branch})), 3200)
    results = []
    for k, (branch, outcome) in enumerate(zip(example['branches'], example['branchOutcomes'])):
        if k:
            m.tap(motion.slot(1))
            events.append({'op': 'select', 'slot': 0})
        m.cue('Copy the puzzle.', motion.slot(k + 2), 1200)
        m.tap(motion.slot(k + 2))
        events.append({'op': 'copy', 'slot': k + 1, 'source': 0})
        cell, digit = branch[0]
        ordinal = ('First', 'Second', 'Third', 'Fourth')[k]
        m.cue(f'{ordinal} copy: put {digit} in {motion.short(cell)}.', motion.cell(cell), 3000)
        m.fill(cell, digit)
        events.append({'op': 'guess', 'slot': k + 1, 'choice': [cell, digit]})
        losing = outcome['lockedGroup']
        cells = outcome['lockedCells']
        digits = ', '.join(map(str, outcome['lockedDigits']))
        m.cue(f'Group {losing} lost {x}. Its {len(cells)} cells must use {digits}.',
              motion.group(cells), 3600)
        for target, d in example['targets']:
            m.cue(f'This cell sees every {z} in that group. Cross out {z}.', motion.cell(target), 2600)
            m.strike(target, d)
            events.append({'op': 'strike', 'slot': k + 1, 'choice': [target, d]})
        m.cue('This copy rules out the note using the locked group.', motion.group(cells), 2600)
        m.now += 900
        results.append(m.now - 200)
        events.append({'op': 'inspect', 'checkpointLabel': f'copy-{k + 1}-result', 'time': results[-1]})
    m.tap(motion.slot(1))
    events.append({'op': 'select', 'slot': 0})
    for k in range(len(example['branches'])):
        m.overlay(k + 2)
        events.append({'op': 'overlay', 'source': k + 1, 'target': 0})
    m.cue(f'Every place for {x} gives the same removal.',
          motion.group([i for i, _ in example['targets']]), 2600)
    for i, d in example['targets']:
        m.cue(f'Cross out {d} in {motion.short(i)}.', motion.cell(i), 1800)
        m.strike(i, d)
        events.append({'op': 'strike', 'slot': 0, 'choice': [i, d]})
    m.cue('Keep the other notes.', motion.BOARD, 2600)
    events.append({'op': 'inspect', 'checkpointLabel': 'final', 'time': m.now - 200})
    grid, cs = proof.starting_position(example, base=base)
    removed = set(map(tuple, example['targets']))
    count = len(example['branches'])
    expected = {
        'initialStatus': 'dilemma', 'boards': count + 1,
        'overlays': [[k, 0] for k in range(1, count + 1)],
        'validSlots': list(range(count + 1)),
        'slotFills': [[k, i // 9, i % 9, d] for k, branch in enumerate(example['branches'], 1) for i, d in branch],
        'fills': [[i // 9, i % 9, d] for i, d in enumerate(grid)],
        'notes': [[i // 9, i % 9, d, (i, d) not in removed] for i in sorted(cs) for d in sorted(cs[i])]
    }
    data = motion.pack(f'ALS-XZ example {number}', example['grid'], m, expected,
                       (example['frames'], example['labels']))
    data['setup'] = proof.starting_setup(example)
    data['presentation']['trialFrames'] = results
    if 'coreCheckpoints' in example:
        states = example['coreCheckpoints']
        labels = [event['checkpointLabel'] for event in events if 'checkpointLabel' in event]
        base._require(set(states) == set(labels), 'Every full-state Core checkpoint required')
        data['presentation']['searchCheckpoints'] = [
            {'time': event['time'], 'state': states[event['checkpointLabel']]}
            for event in events if 'checkpointLabel' in event]
    return data


def validate_story(data, example, *, base, motion, number):
    base._require('coreCheckpoints' in example, 'Actual Core full-state checkpoints required')
    canonical = build(example, number, base=base, motion=motion)
    encode = lambda value: json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)
    base._require(encode(data) == encode(canonical),
                  'ALS-XZ story must show every named locked-group copy and only its proved note strikes')
