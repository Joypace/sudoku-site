"""PRIVATE links-production-v3 proposal; original owning PROOFS must run first.

Derive named premises from ordinary candidates, never the native GUI selector.
Recorded structure is checked here; SINGLE truth and actual candidate-mask
comparisons remain independently bound private Core/native responsibilities.
"""
import copy
import hashlib
import json
import math
import re

SLUGS = {'skyscraper', 'two-string-kite', 'xy-wing'}
MASK_EVIDENCE = 'source-bound inline native candidate-mask comparisons at every checkpoint; no independently serialized native mask tables'


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def canonical_sha256(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def _same(a, b):
    return canonical(a) == canonical(b)


def profile(example, position, require):
    """Named profiles only, after the caller's original owning theorem proof."""
    slug = example['slug']; require(slug in SLUGS, 'Unsupported links production profile')
    grid, units, cs = position(example); p = example['pattern']; inspections = []
    def ints(v, count, lo, hi, why):
        require(type(v) is list and len(v) == count and all(type(x) is int and lo <= x <= hi for x in v) and len(set(v)) == count, why)
        return v
    def digit(v):
        require(type(v) is int and 1 <= v <= 9, 'Typed named digit required'); return v
    def choices(rows, why):
        require(type(rows) is list and bool(rows), why)
        for q in rows:
            require(type(q) is list and len(q) == 2 and type(q[0]) is int and 0 <= q[0] < 81 and type(q[1]) is int and 1 <= q[1] <= 9, why)
        require(len({tuple(q) for q in rows}) == len(rows), why)
    def stop(frame, cells, d=None):
        labels = ([[i//9, i%9, v] for i in cells for v in sorted(cs[i])] if d is None else [[i//9, i%9, d] for i in cells])
        require(len(labels) == 2, 'Exactly two actual premise labels required')
        inspections.append({'kind': 'statusStop', 'frames': [frame], 'labels': labels})
    if slug == 'xy-wing':
        pivot = p['pivot']; require(type(pivot) is int and 0 <= pivot < 81, 'Typed named pivot required')
        wings = ints(p['wings'], 2, 0, 80, 'Typed distinct named wings required')
        require(pivot not in wings, 'Distinct pivot and wings required')
        ds = ints(p['digits'], 2, 1, 9, 'Typed pivot pair required'); d = digit(p['digit'])
        require(d not in ds and cs.get(pivot) == set(ds), 'Original genuine pivot pair required')
        require(all(len(cs.get(i, set())) == 2 and d in cs[i] and len(cs[i] & set(ds)) == 1 for i in wings) and len({next(iter(cs[i] & set(ds))) for i in wings}) == 2, 'Original distinct wing pairs required')
        cells = sorted([pivot, *wings])
        for i in cells:stop([i//9, i%9, 1, 1], [i])
    else:
        d = digit(p['digit']); links = p['links']
        require(type(links) is list and len(links) == 2, 'Two original named links required')
        for link in links:ints(link, 2, 0, 80, 'Typed original link cells required')
        cells = [i for link in links for i in link]; require(len(set(cells)) == 4, 'Four distinct original link cells required')
        if slug == 'skyscraper':require(p['orientation'] in ('rows', 'columns'), 'Original Skyscraper orientation required')
        for index, link in enumerate(links):
            kind = ('row' if p['orientation'] == 'rows' else 'column') if slug == 'skyscraper' else ('row' if index == 0 else 'column')
            n = link[0]//9 if kind == 'row' else link[0]%9
            unit = units[(0 if kind == 'row' else 9)+n]
            places = sorted(i for i in unit if d in cs.get(i, set()))
            require(len(places) == 2 and places == sorted(link), 'Complete original named link positions required')
            stop([n, 0, 1, 9] if kind == 'row' else [0, n, 9, 1], places, d)
    require(_same(example['frames'], [v['frames'][0] for v in inspections]), 'Original named premise reading order required')
    branches = example['branches']; targets = example['targets']
    require(type(branches) is list and len(branches) == 2, 'Two original founder alternatives required')
    for b in branches:choices(b, 'Typed nonempty original branch required')
    choices(targets, 'Typed complete original targets required')
    founder = branches[0][0][0]
    require(founder in cs and len(cs[founder]) == 2 and all(b[0][0] == founder for b in branches), 'Same genuine bivalue founder required')
    require(sorted(b[0][1] for b in branches) == sorted(cs[founder]), 'Exhaust both original founder candidates')
    if slug == 'skyscraper':
        require(founder in cells and d in cs[founder], 'Named-link Skyscraper founder required')
        require(sorted(len(b) for b in branches) == [1, 3], 'Skyscraper needs exactly zero/two forced tails')
        for b in branches:
            require(len(b) == (1 if b[0][1] == d else 3), 'Skyscraper direct-digit branch must have zero tails')
            require(all(i in cells and i != founder and v == d for i, v in b[1:]), 'Only original named link forced tails allowed')
    else:
        require(all(len(b) == 2 for b in branches), 'Kite/XY need exactly one forced tail each')
        if slug == 'xy-wing':require(founder == p['pivot'] and all(b[1][0] in p['wings'] and b[1][1] == p['digit'] for b in branches), 'Original pivot founder/wing tails required')
        else:require(founder in cells and all(b[1][0] in cells and b[1][0] != founder and b[1][1] == d for b in branches), 'Original kite named-link tails required')
    coverage = {'kind': 'founder-candidates', 'cell': founder, 'digits': sorted(cs[founder])}
    return coverage, inspections, branches, targets, grid, cs


def validate(scenario, example, source, require, *, position):
    def integer(v, lo, hi, why):
        require(type(v) is int and lo <= v <= hi, why)
    def exact(v, keys, why):
        require(type(v) is dict and set(v) == set(keys), why)
    def vector(v, bounds, why):
        require(type(v) is list and len(v) == len(bounds), why)
        for x, (lo, hi) in zip(v, bounds):integer(x, lo, hi, why)
    def choice(q):vector(q, [(0, 80), (1, 9)], 'Typed trial choice required')
    def premise(frames, labels):
        require(type(frames) is list and frames and type(labels) is list and labels, 'Nonempty actual premise required')
        for f in frames:
            vector(f, [(0, 8), (0, 8), (1, 9), (1, 9)], 'Typed actual frame required')
            require(f[0]+f[2] <= 9 and f[1]+f[3] <= 9, 'Frame outside board')
        for q in labels:vector(q, [(0, 8), (0, 8), (1, 9)], 'Typed actual labels required')
    def snapshot(s):
        exact(s, {'boards', 'boardCount', 'displaySlot', 'canUndo', 'canRedo', 'redo'}, 'Exact snapshot required')
        integer(s['boardCount'], 1, 4, 'Typed board count required')
        require(type(s['boards']) is list and len(s['boards']) == s['boardCount'], 'Board count mismatch')
        for slot, b in enumerate(s['boards']):
            exact(b, {'slot', 'host', 'overlays', 'fills', 'notes', 'status', 'valid', 'singles', 'warnings',
                      'crowdedConstraints', 'starvingConstraints', 'uniquenessGroups'}, 'Exact board required')
            integer(b['slot'], slot, slot, 'Typed ordered occupied slot required')
            require(b['host'] is None or type(b['host']) is int and b['host'] == 0, 'Invalid native host')
            require(type(b['overlays']) is list, 'Typed overlays required')
            for i in b['overlays']:integer(i, 1, 3, 'Typed overlay required')
            require(len(b['overlays']) == len(set(b['overlays'])), 'Duplicate overlay')
            require(type(b['fills']) is list and len(b['fills']) == 81, '81 actual fills required')
            for v in b['fills']:integer(v, -1, 8, 'Typed actual fill required')
            require(type(b['notes']) is list and len(b['notes']) == 729 and all(type(v) is bool for v in b['notes']), '729 boolean notes required')
            integer(b['singles'], 0, 729, 'Typed singles count required')
            require(b['valid'] is True and b['status'] in ['dilemma', 'definite', 'solved'] and
                    (b['status'] == 'definite') == (b['singles'] > 0) and
                    (b['status'] == 'solved') == (-1 not in b['fills']), 'Invalid recorded trial status')
            exact(b['warnings'], {'starving', 'crowded', 'uniqueness', 'conflict', 'warningCells', 'conflictGroups'}, 'Exact warning counters required')
            for v in b['warnings'].values():integer(v, 0, 0, 'Trials must be warning-free')
            for key in ['crowdedConstraints', 'starvingConstraints', 'uniquenessGroups']:
                require(type(b[key]) is list and b[key] == [], 'Unexpected warning groups')
        integer(s['displaySlot'], 0, s['boardCount']-1, 'Occupied display required')
        require(type(s['canUndo']) is bool and s['canRedo'] is False and s['redo'] is None, 'Fresh typed history required')
    def masks(table):
        exact(table, {'0'}, 'Root-only panel masks required')
        require(type(table['0']) is list and len(table['0']) == 81, '81 panel masks required')
        for v in table['0']:integer(v, 0, 511, 'Typed nine-bit mask required')

    t = source.get('productionTimeline')
    exact(t, {'schema', 'scenarioSHA256', 'durationMs', 'actions', 'inspections', 'checkpoints'}, 'Exact generic timeline required')
    integer(t['schema'], 2, 2, 'Unsupported timeline schema')
    for name, value in [('productionTimelineSHA256', example.get('productionTimelineSHA256')),
                        ('productionRecipeSHA256', example.get('productionRecipeSHA256')),
                        ('scenarioSHA256', example.get('scenarioSHA256'))]:
        require(type(value) is str and re.fullmatch('[a-f0-9]{64}', value) is not None, 'Missing '+name+' anchor')
    try:hashed = canonical_sha256(t)
    except (ValueError, TypeError):require(False, 'Invalid canonical timeline');return
    require(hashed == example['productionTimelineSHA256'] and t['scenarioSHA256'] == example['scenarioSHA256'], 'Timeline/scenario anchor mismatch')
    require(source.get('recipeSHA256') == example['productionRecipeSHA256'], 'Recipe anchor mismatch')
    require(source.get('candidateMaskEvidence') == MASK_EVIDENCE, 'Misstated native candidate-mask evidence')
    integer(t['durationMs'], 1, 3600000, 'Typed actual duration required'); end = t['durationMs']*1000
    grid = example['grid']; require(type(grid) is str and re.fullmatch('[0-9]{81}', grid) is not None, 'Original clues required')
    require(scenario.get('grid') == grid and scenario.get('style') == 'chill' and scenario.get('setup') == [] and scenario.get('final', []) == [], 'Original Chill/no-setup intent required')
    duration = scenario['presentation']['duration']; integer(duration, 1, 3600000, 'Typed intended duration required')
    coverage, descriptors, branches, targets, g, cs = profile(example, position, require)
    require(_same(source.get('coverage'), coverage), 'Theorem-specific branch coverage differs')
    require(type(branches) is list and 2 <= len(branches) <= 3, 'Two or three owning branches required')
    for b in branches:
        require(type(b) is list and 1 <= len(b) <= 3, 'One founder and zero to two forced fills required')
        for q in b:choice(q)
    require(type(targets) is list and bool(targets), 'Complete owning targets required')
    for q in targets:choice(q)
    require(len({tuple(q) for q in targets}) == len(targets), 'Duplicate target')
    expected_masks = {'0': [sum(1 << (d-1) for d in cs.get(i, set())) if not g[i] else 0 for i in range(81)]}
    intent = []
    for k, b in enumerate(branches):
        if k:intent.append({'op': 'select', 'slot': 0})
        intent.append({'op': 'copy', 'source': 0, 'target': k+1})
        intent.extend({'op': 'guess' if j == 0 else 'forced', 'slot': k+1, 'choice': q} for j, q in enumerate(b))
    intent.append({'op': 'select', 'slot': 0})
    intent.extend({'op': 'overlay', 'source': k+1, 'target': 0} for k in range(len(branches)))
    intent.extend({'op': 'strike', 'slot': 0, 'choice': q} for q in targets)
    frames = scenario['frames']; require(type(frames) is list and frames, 'Owning physical recipe required')
    effects = []; last = -1
    for i, f in enumerate(frames):
        require(type(f) is dict and f.get('do') in ['hover', 'tap', 'down', 'move', 'ready', 'up', 'depart', 'hide'], 'Unexpected owning input')
        integer(f.get('time'), 0, duration, 'Typed owning frame time required'); require(f['time'] >= last, 'Owning frame chronology');last=f['time']
        if f['do'] in ['tap', 'down']:effects.append((i, f))
    require(len(effects) == len(intent), 'Owning action count differs')
    for event, (i, f) in zip(intent, effects):
        op = event['op']; at = f.get('at'); require(type(at) is dict, 'Owning target required')
        if op in ['copy', 'select']:
            require(f['do'] == 'tap' and type(f.get('count')) is int and f['count'] == 1 and
                    _same(at, {'part': 'slot', 'slot': event.get('target', event.get('slot'))+1}), 'Owning slot action differs')
        elif op == 'overlay':require(f['do'] == 'down' and _same(at, {'part': 'slot', 'slot': event['source']+1}), 'Owning overlay source differs')
        else:
            q = event['choice']; require(_same(at.get('cell'), [q[0]//9, q[0]%9]) and at.get('part') == 'cell', 'Owning choice cell differs')
            if op == 'forced':require(f['do'] == 'tap' and type(f.get('count')) is int and f['count'] == 2, 'Owning forced double tap differs')
            else:require(f['do'] == 'down' and ('inputDelay' in f) == (op == 'strike'), 'Owning wheel mode differs')
            if op == 'strike':require(type(f['inputDelay']) is int and f['inputDelay'] == 440, 'Owning quick-note delay differs')
        body = []
        for stop in frames[i+1:]:
            if stop['do'] == 'depart':break
            body.append(stop)
        else:require(False, 'Missing owning depart boundary');return
        event.update(requestedTimeUs=f['time']*1000, requestedEndUs=stop['time']*1000)
        if op == 'overlay':require(any(x['do'] == 'move' and _same(x.get('at'), {'part': 'slot', 'slot': 1}) for x in body), 'Owning overlay host differs')
        if op == 'guess':require(any(x['do'] == 'ready' and type(x.get('digit')) is int and x['digit'] == event['choice'][1] for x in body), 'Owning founding digit differs')
        if op in ['guess', 'strike']:
            require(event['choice'][1] != 5, 'Unsupported wheel-center digit')
            moves = [x for x in body if x['do'] == 'move'];require(len(moves) == 1, 'One owning wheel move required')
            at2 = moves[0].get('at'); require(type(at2) is dict and at2.get('part') == 'cell' and _same(at2.get('cell'), at['cell']), 'Owning wheel cell differs')
            offset = at2.get('offset'); require(type(offset) is list and len(offset) == 2 and all(type(v) in [int, float] and math.isfinite(v) for v in offset), 'Finite wheel offset required')
            sign = lambda v: (v > 0)-(v < 0); d=event['choice'][1]
            require([sign(v) for v in offset] == [(d-1)%3-1, (d-1)//3-1], 'Owning wheel direction differs')
    checks = scenario.get('expected');require(type(checks) is dict, 'Owning expectations required')
    required = {'initialStatus': 'dilemma', 'boards': len(branches)+1,
                'slotFills': [[slot, i//9, i%9, d] for slot, b in enumerate(branches, 1) for i, d in b],
                'overlays': [[slot, 0] for slot in range(1, len(branches)+1)], 'validSlots': list(range(len(branches)+1)),
                'notes': [[i//9, i%9, d, False] for i, d in targets]}
    for key, value in required.items():require(_same(checks.get(key), value), 'Owning expectation differs: '+key)

    actions=t['actions']; require(type(actions) is list and len(intent)+len(descriptors) <= len(actions) <= len(intent)+324*len(descriptors), 'Bounded complete actual action list required')
    cps=t['checkpoints']; require(type(cps) is list and len(cps) == len(actions)+1, 'One checkpoint per actual action required')
    for cp in cps:
        exact(cp, {'step', 'phase', 'timeUs', 'state'}, 'Exact actual checkpoint required');integer(cp['step'], 0, len(actions), 'Typed checkpoint step required');integer(cp['timeUs'], 0, end, 'Typed checkpoint time required');snapshot(cp['state'])
    initial=cps[0]; state=initial['state']; root=state['boards'][0]
    require(_same({k: initial[k] for k in ['step', 'phase', 'timeUs']}, {'step': 0, 'phase': 'initial', 'timeUs': 0}), 'Fresh initial checkpoint required')
    require(state['boardCount'] == 1 and state['displaySlot'] == 0 and state['canUndo'] is False and root['fills'] == [int(c)-1 for c in grid] and root['status'] == 'dilemma' and root['host'] is None and root['overlays'] == [] and all(root['notes']), 'Initial raw settled Root required')
    episodes=t['inspections']; require(type(episodes) is list and len(episodes) == len(descriptors), 'Complete native inspection sequence required')
    matched=[]; prior_end=0
    for index, (descriptor, episode) in enumerate(zip(descriptors, episodes)):
        panel=descriptor['kind'] == 'panelDigitHold'
        keys={'kind', 'descriptorIndex', 'observedStartUs', 'viewEndUs', 'matchedActionIndex'} | ({'digit', 'relevantChoices', 'marks', 'beforeState', 'releasedState', 'releasedMappedLabel'} if panel else {'frames', 'labels'})
        exact(episode, keys, 'Exact inspection episode required');integer(episode['descriptorIndex'], index, index, 'Typed descriptor index required');integer(episode['matchedActionIndex'], 0, len(actions)-1, 'Typed matched action required')
        require(episode['kind'] == descriptor['kind'], 'Wrong native inspection mode')
        integer(episode['observedStartUs'], prior_end, end, 'Successive observed premise required');integer(episode['viewEndUs'], episode['observedStartUs']+500000, end, 'Premise needs 500ms continuous viewing');prior_end=episode['viewEndUs']
        ai=episode['matchedActionIndex'];require(not matched or ai > matched[-1], 'Inspection actions must be successive');matched.append(ai);a=actions[ai]
        require(type(a) is dict and a.get('op') == ('panelDigitHold' if panel else 'statusTap'), 'Inspection must bind a genuine input')
        integer(a.get('startUs'), 0, end, 'Typed inspection start required');integer(a.get('endUs'), a['startUs']+1, end, 'Typed inspection end required')
        require(a['startUs'] <= episode['observedStartUs'] <= a['endUs'], 'Observation outside physical input')
        if not panel:
            premise(episode['frames'], episode['labels'])
            require(a['endUs'] <= episode['viewEndUs'] and _same(episode['frames'], descriptor['frames']) and _same(episode['labels'], descriptor['labels']) and _same(a.get('frames'), episode['frames']) and _same(a.get('labels'), episode['labels']), 'Actual status premise differs')
        else:
            require(episode['viewEndUs'] <= a['endUs'] and _same(episode['digit'], descriptor['digit']) and _same(episode['relevantChoices'], descriptor['relevantChoices']) and _same(a.get('digit'), descriptor['digit']) and _same(a.get('descriptorIndex'), index), 'Actual panel descriptor differs')
            require(_same(episode['beforeState'], state) and _same(episode['releasedState'], state) and episode['releasedMappedLabel'] is None, 'Panel hold/release mutated Root')
            rows=episode['marks'];require(type(rows) is list and len(rows) == 18, '18 continuous actual map frames required')
            d=descriptor['digit']; notes=sorted(i*9+d-1 for i in cs if d in cs[i]);fills=[i for i,v in enumerate(g) if v == d]
            previous_frame=None; previous_time=None
            for row in rows:
                exact(row, {'frame', 'contactDown', 'timeUs', 'mappedLabel', 'asked', 'highlightedNotes', 'peerFills', 'state', 'candidateMasks'}, 'Exact map observation required')
                integer(row['frame'], 0, 1000000, 'Typed native frame required');integer(row['timeUs'], episode['observedStartUs'], episode['viewEndUs'], 'Typed held time required')
                integer(row['mappedLabel'], d-1, d-1, 'Typed actual held digit required')
                require(row['contactDown'] is True and row['asked'] is True and _same(row['highlightedNotes'], notes) and _same(row['peerFills'], fills), 'Incomplete/interrupted boardwide map')
                if previous_frame is not None:require(row['frame'] == previous_frame+1 and 0 < row['timeUs']-previous_time <= 33334, 'Native map frame/time gap')
                snapshot(row['state']);masks(row['candidateMasks'])
                require(_same(row['state'], state) and _same(row['candidateMasks'], expected_masks), 'Held Root state/masks differ')
                previous_frame=row['frame'];previous_time=row['timeUs']
            require(rows[0]['timeUs'] == episode['observedStartUs'] and rows[-1]['timeUs'] == episode['viewEndUs'], 'Claimed map interval differs from recorded frames')
    prefix_end=max(episodes[-1]['viewEndUs'], actions[matched[-1]]['endUs'])
    shift=max(1, prefix_end-intent[0]['requestedTimeUs']+1); previous=0; number=0; prefix=0; episode_index=0
    expected_boards=[{k: copy.deepcopy(root[k]) for k in ['slot','host','overlays','fills','notes']}]; display=0
    for index,(a,cp) in enumerate(zip(actions,cps[1:])):
        require(type(a) is dict and type(a.get('op')) is str, 'Typed actual action required');op=a['op']
        integer(a.get('startUs'), previous, end, 'Actual input chronology');integer(a.get('endUs'), a['startUs']+1, end, 'Positive input duration required');previous=a['endUs']
        nextstart=actions[index+1].get('startUs') if index+1 < len(actions) else end;integer(nextstart, a['endUs'], end, 'Next input chronology')
        require(cp['step'] == index+1 and cp['phase'] == op and a['endUs'] <= cp['timeUs'] <= nextstart, 'Checkpoint outside input window')
        if op in ['statusTap','panelDigitHold']:
            require(number == 0 and episode_index < len(episodes) and a['requestedTimeUs'] is None, 'Unexpected inspection during proof actions')
            require(a['startUs'] >= (episodes[episode_index-1]['viewEndUs'] if episode_index else 0), 'Next inspection interrupts premise viewing')
            if op == 'statusTap':
                exact(a, {'op','startUs','endUs','statusIndex','frames','labels','requestedTimeUs'}, 'Exact physical status tap required');integer(a['statusIndex'],0,323,'Typed status index required');premise(a['frames'],a['labels'])
                require(descriptors[episode_index]['kind'] == 'statusStop', 'Status cycling cannot replace digit hold')
            else:
                exact(a, {'op','digit','descriptorIndex','requestedTimeUs','startUs','endUs'}, 'Exact physical panel hold required')
                require(index == matched[episode_index], 'Unrequested panel hold')
            require(_same(cp['state'], state), 'Inspection changes complete Root/history');prefix+=1
            if index == matched[episode_index]:episode_index+=1
            continue
        require(episode_index == len(episodes) and prefix == matched[-1]+1 and a['startUs'] >= prefix_end, 'Proof starts before full native premise')
        require(number < len(intent), 'Extra actual proof operation');event=intent[number];number+=1
        keys=set(event)-{'requestedTimeUs','requestedEndUs'}
        exact(a, keys|{'requestedTimeUs','requestedEndUs','scheduleShiftUs','startUs','endUs','latenessUs'}, 'Exact proof operation required')
        require(_same({k:a[k] for k in keys},{k:event[k] for k in keys}), 'Owning proof projection/order differs')
        for key in ['requestedTimeUs','requestedEndUs','scheduleShiftUs','latenessUs']:integer(a[key],0,3600000000,'Typed actual pacing required')
        require(a['requestedTimeUs'] == event['requestedTimeUs'] and a['requestedEndUs'] == event['requestedEndUs'] and a['scheduleShiftUs'] == shift and 0 <= a['startUs']-event['requestedTimeUs']-shift <= 33334 and a['latenessUs'] == a['startUs']-event['requestedTimeUs']-shift, 'Unexplained actual schedule stretch')
        shift+=max(0,a['endUs']-(event['requestedEndUs']+shift))
        if op == 'copy':
            b=copy.deepcopy(expected_boards[0]);b['slot']=event['target'];expected_boards.append(b);display=event['target']
        elif op == 'select':display=event['slot']
        elif op in ['guess','forced']:
            slot=event['slot'];i,d=event['choice'];before=cps[index]['state']['boards'][slot]
            require(before['status'] == ('dilemma' if op == 'guess' else 'definite'), 'Recorded guess/forced precondition differs')
            require(expected_boards[slot]['fills'][i] == -1, 'Trial overwrites a clue/fill');expected_boards[slot]['fills'][i]=d-1
        elif op == 'overlay':expected_boards[0]['overlays'].append(event['source']);expected_boards[event['source']]['host']=0;display=0
        elif op == 'strike':
            i,d=event['choice'];require(expected_boards[0]['notes'][i*9+d-1] is True,'Repeated Root strike');expected_boards[0]['notes'][i*9+d-1]=False
        actual=cp['state'];require(actual['boardCount'] == len(expected_boards) and actual['displaySlot'] == display and actual['canUndo'] is True, 'Recorded tray/display/history differs')
        for b,wanted in zip(actual['boards'],expected_boards):require(_same({k:b[k] for k in wanted},wanted),'Recorded fills/notes/overlays differ from exact recipe')
    require(number == len(intent) and end >= duration*1000+shift, 'Incomplete proof or shortened intended pacing')
    tail=source.get('handDeparture');exact(tail,{'startUs','hiddenUs','destination','pointerDown','coreStateUnchanged'},'Exact retained-proof departure required')
    integer(tail['startUs'],previous,end,'Typed departure start');integer(tail['hiddenUs'],tail['startUs'],end,'Typed hand-hide time')
    require(type(tail['destination']) is list and len(tail['destination']) == 2 and all(type(v) in [int,float] and math.isfinite(v) for v in tail['destination']), 'Finite hand destination required')
    require(tail['pointerDown'] is False and tail['coreStateUnchanged'] is True and end >= tail['hiddenUs']+3000000, 'Unobscured retained proof needs three seconds')
    return t
