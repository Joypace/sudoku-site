"""Public admission for implemented focus-first profiles; generic SVG/C6 guards stay owning.

Private Core/native/visual qualification authenticates actual SINGLE/paint facts.
This consumer binds the published proof, scenario, annotation and state deltas;
it is not a Sudoku engine or a way to authenticate self-declared capture hashes.
"""
import copy
import hashlib
import json
import re
from pathlib import Path
import importlib.util

_plan_spec = importlib.util.spec_from_file_location('skyscraper_lesson_plan', Path(__file__).with_name('skyscraper_lesson_plan.py'))
lesson = importlib.util.module_from_spec(_plan_spec)
_plan_spec.loader.exec_module(lesson)

SLUGS = frozenset({'skyscraper','two-string-kite','xy-wing','swordfish','x-wing','naked-pair','hidden-pair','pointing','claiming','locked-pair','naked-triple','locked-triple','hidden-triple','xyz-wing','w-wing','empty-rectangle','turbot-fish'})
ANCHORS = frozenset({'productionCapture', 'productionRecipeSHA256', 'productionTimelineSHA256'})
MASK_EVIDENCE = 'Full state/masks/fixes per annotation frame; inline actual Core comparisons at every semantic step'


def _sha(data): return hashlib.sha256(data).hexdigest()
def _same(a, b): return lesson.same(a, b)


def _json(text, require):
    def pairs(items):
        result = {}
        for k, v in items:
            require(k not in result, 'Duplicate JSON key')
            result[k] = v
        return result
    def constant(value): raise ValueError('Nonfinite JSON constant: ' + value)
    return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)


def _state(state, grid, require):
    fixes = [d != '0' for d in grid]
    combined = copy.deepcopy(state)
    for b in combined['boards']: b['fixes'] = fixes
    lesson.validate_snapshot(combined)
    require(state['canRedo'] is False and state['redo'] is None, 'Fresh history must have no redo')
    for b in state['boards']:
        require(b['valid'] is True and b['status'] in ['dilemma', 'definite'], 'All actual boards must remain valid')
        lesson.integer(b['singles'], 0, 729)
        require(_same(b['warnings'], {'starving': 0, 'crowded': 0, 'uniqueness': 0,
            'conflict': 0, 'warningCells': 0, 'conflictGroups': 0}) and
            b['crowdedConstraints'] == b['starvingConstraints'] == b['uniquenessGroups'] == [],
            'Unexpected actual warning')
        require(all(not fixes[i] or b['fills'][i] == int(grid[i])-1 for i in range(81)),
                'Original givens changed')


def validate(scene, example, source, *, scene_bytes, trusted_slug, proof, position, share_grid, require):
    require(trusted_slug in SLUGS, 'Only supported trusted lesson routes admit v5')
    # The outer validator retains this same owning proof FIRST. Rechecking the
    # original certificate below is small and keeps this public API safe alone.
    proof(trusted_slug, example)
    require(type(scene_bytes) is bytes and _same(_json(scene_bytes, require), scene),
            'Exact installed scenario bytes differ from parsed scene')
    scene_sha = _sha(scene_bytes)
    require(example.get('scenarioSHA256') == source.get('story', {}).get('sha256') == scene_sha,
            'New raw scenario/story anchor mismatch')
    require(source.get('kind') == 'production-vector' and source.get('productDirty') is False,
            'Qualified production vector source required')
    require(type(source.get('lessonExperience')) is dict and
            set(source['lessonExperience']) == {'recipeText'}, 'Exact v5 metadata envelope required')
    text = source['lessonExperience']['recipeText']
    require(type(text) is str, 'Exact raw UTF-8 recipe text required')
    raw = text.encode('utf-8')
    for key in ['productionRecipeSHA256', 'productionTimelineSHA256']:
        require(type(example.get(key)) is str and re.fullmatch('[a-f0-9]{64}', example[key]) is not None,
                'Missing production anchor')
    require(_sha(raw) == source.get('recipeSHA256') == example['productionRecipeSHA256'],
            'Exact raw recipe SHA mismatch')
    packet = _json(raw, require)
    require(type(packet) is dict and set(packet) == {'schema', 'protocol', 'theoremCertificate',
        'lessonPlan', 'scenario', 'theoremCertificateSHA256', 'lessonPlanSHA256', 'scenarioSHA256'},
        'Exact public recipe packet required; no operational fields')
    lesson.integer(packet['schema'], 1, 1)
    require(packet['protocol'] == ('lesson-experience-v6'if trusted_slug in ['turbot-fish','naked-pair','locked-pair','naked-triple','empty-rectangle','locked-triple','w-wing','xy-wing','xyz-wing']else'lesson-experience-v5'), 'Expected recorded lesson protocol for this route'if trusted_slug in ['turbot-fish','naked-pair','locked-pair','naked-triple','empty-rectangle','locked-triple','w-wing','xy-wing','xyz-wing']else'Explicit v5 packet required')
    cert, plan = packet['theoremCertificate'], packet['lessonPlan']
    for key, value in [('theoremCertificateSHA256', cert), ('lessonPlanSHA256', plan),
                       ('scenarioSHA256', packet['scenario'])]:
        require(packet[key] == _sha(lesson.canonical(value).encode('utf-8')), 'Canonical inner digest mismatch')
    require(_same(packet['scenario'], scene), 'Installed scenario differs from recorded recipe')
    require(plan['slug'] == trusted_slug and example.get('slug', trusted_slug) == trusted_slug,
            'Untrusted lesson route')
    require(example.get('id') == f"example-{plan['index']}", 'Public case index differs')
    # Exactly THREE production anchors and trusted slug are removed. Scenario
    # SHA is NOT stripped: replace its historical value only in this comparison
    # copy with the separately verified NEW installed raw scene digest.
    projected_cert = copy.deepcopy(cert); projected_cert['scenarioSHA256'] = scene_sha
    animation = f"example-{plan['index']}.svg"
    require(cert.get('animation', animation) == example.get('animation') == animation,
            'Exact public animation filename required')
    projected_cert['animation'] = animation
    project = lambda e: {k: v for k, v in e.items() if k not in ANCHORS | {'slug'}}
    require(_same(project(example), project(projected_cert)), 'Original non-anchor certificate fields changed')
    highlight = lesson.validate_lesson_document(plan, lesson.canonical(cert).encode('utf-8'),
        proof=proof, position=position, share_grid=share_grid)
    lesson.validate_scenario(scene, plan, cert)
    timeline = source.get('productionTimeline')
    require(type(timeline) is dict and set(timeline) == {'schema', 'scenarioSHA256', 'durationMs',
        'actions', 'inspections', 'checkpoints'}, 'Exact v5 timeline schema required')
    lesson.integer(timeline['schema'], 2, 2)
    require(_sha(lesson.canonical(timeline).encode('utf-8')) == example['productionTimelineSHA256']
            and timeline['scenarioSHA256'] == scene_sha and timeline['inspections'] == [],
            'Actual timeline anchor/inspection mismatch')
    require(_same(source.get('coverage'), plan['coverage']) and
            source.get('candidateMaskEvidence') == MASK_EVIDENCE, 'Coverage or native evidence claim differs')
    actions, checks = timeline['actions'], timeline['checkpoints']
    lesson.validate_demonstration_operations(actions, plan, plan['targets'])
    require(type(checks) is list and len(checks) == len(actions)+1, 'Every action needs full native checkpoint')
    initial = checks[0]['state']; grid = cert['grid']
    _state(initial, grid, require)
    root = initial['boards'][0]
    require(_same(checks[0], {'step': 0, 'phase': 'initial', 'timeUs': 0, 'state': initial}) and
            initial['boardCount'] == 1 and initial['displaySlot'] == 0 and initial['canUndo'] is False and
            root['slot'] == 0 and root['host'] is None and root['overlays'] == [] and
            root['fills'] == [int(d)-1 for d in grid] and all(v is True for v in root['notes']) and
            root['status'] == 'dilemma' and root['singles'] == 0, 'Original raw Dilemma initial state differs')
    g, units, cs = position(cert)
    masks = {'0': [sum(1 << (d-1) for d in cs.get(i, set())) if not g[i] else 0 for i in range(81)]}
    fixes = {'0': [d != '0' for d in grid]}
    lesson.validate_native_highlight(actions[0], plan['highlight'], initial, fixes, masks)
    lesson.validate_pacing(actions, timeline['durationMs'], source['handDeparture'], scene)
    previous = initial
    for i, (a, cp) in enumerate(zip(actions, checks[1:])):
        require(cp['step'] == i+1 and cp['phase'] == a['op'], 'Native checkpoint identity differs')
        lesson.integer(cp['timeUs'], a['endUs'], actions[i+1]['startUs'] if i+1 < len(actions)
                       else timeline['durationMs']*1000)
        now = cp['state']; _state(now, grid, require)
        expected = {b['slot']: {'fills': list(b['fills']), 'notes': list(b['notes']),
                    'host': b['host'], 'overlays': list(b['overlays'])} for b in previous['boards']}
        display = previous['displaySlot']; op = a['op']
        if op == 'copy':
            require(a['target'] not in expected and a['source'] == display == 0, 'Copy must use original Root')
            expected[a['target']] = copy.deepcopy(expected[0]); display = a['target']
        elif op == 'select': display = a['slot']
        elif op in ['place', 'forced']:
            cell, digit = a['choice']; require(a['slot'] == display and expected[display]['fills'][cell] == -1,
                                             'Fill must target active empty guest cell')
            expected[display]['fills'][cell] = digit-1
        elif op == 'overlay':
            require(display == a['target'] == 0, 'Real overlay must target Root')
            expected[a['source']]['host'] = 0; expected[0]['overlays'].append(a['source'])
        elif op == 'strike':
            cell, digit = a['choice']; require(display == a['slot'] == 0, 'Strike must target Root')
            expected[0]['notes'][cell*9+digit-1] = False
        actual = {b['slot']: {k: b[k] for k in ['fills', 'notes', 'host', 'overlays']} for b in now['boards']}
        require(_same(actual, expected) and now['displaySlot'] == display, 'Unexpected native fill/note/tray effect')
        if op == 'lessonHighlight': require(_same(now, previous), 'Annotation checkpoint changed Core')
        previous = now
    require(source.get('capture') == example.get('productionCapture') and
            type(source.get('capture')) is dict, 'Production C6 anchor mismatch')
    return packet
