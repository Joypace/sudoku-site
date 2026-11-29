"""Bind actual forced-lesson inputs to pedagogical intent.

No SDK/UI simulation: private capture admission owns exact Core note outcomes,
actual RevealRun evidence and producer authenticity. Public snapshots use the
existing lessonSnapshot encoding (fills -1/0..8; notes 729 booleans).
"""
import hashlib
import json
import re

SLUGS = {'full-house','naked-single','hidden-single'}
TOP = {'schema','scenarioSHA256','durationMs','actions','reveal','checkpoints'}
CAPTURE_PHASES = ['initial','reveal','postFill']


def canonical_sha256(value):
    """UTF-8, sorted keys, no spaces/ASCII escaping/NaN; no trailing newline."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def validate(scenario, example, source, require):
    """Owning math/story validation runs first; capture's six keys stay intact."""
    def exact(value, keys, message):
        require(type(value) is dict and set(value) == set(keys), message)
    def integer(value, low, high, message):
        require(type(value) is int and low <= value <= high, message)
    def vectors(value, length, bounds, message):
        require(type(value) is list and bool(value), message)
        for row in value:
            require(type(row) is list and len(row) == length, message)
            for n,(low,high) in zip(row,bounds):integer(n,low,high,message)
    def premise(frames, labels):
        vectors(frames,4,[(0,8),(0,8),(1,9),(1,9)],'Invalid typed reveal frames')
        require(all(r+rs <= 9 and c+cs <= 9 for r,c,rs,cs in frames),'Reveal outside board')
        vectors(labels,3,[(0,8),(0,8),(1,9)],'Invalid typed reveal labels')
    timeline = source.get('productionTimeline')
    exact(timeline,TOP,'Invalid production timeline schema')
    require(type(timeline['schema']) is int and timeline['schema'] == 1,'Unsupported production timeline version')
    require(example.get('slug') in SLUGS,'Unsupported forced production lesson')
    require(type(example.get('productionTimelineSHA256')) is str and
            re.fullmatch('[a-f0-9]{64}',example['productionTimelineSHA256']) is not None,'Missing production timeline anchor')
    # Reject non-JSON/nonfinite input before hashing. JSON snapshots are typed below.
    try:digest=canonical_sha256(timeline)
    except (ValueError,TypeError):require(False,'Invalid canonical production timeline');return
    require(digest == example['productionTimelineSHA256'],'Production timeline anchor mismatch')
    require(type(timeline['scenarioSHA256']) is str and timeline['scenarioSHA256'] == example.get('scenarioSHA256') and
            re.fullmatch('[a-f0-9]{64}',timeline['scenarioSHA256']) is not None,'Timeline/scenario mismatch')
    integer(timeline['durationMs'],1,3600000,'Invalid timeline duration')
    end = timeline['durationMs']*1000
    integer(example['cell'],0,80,'Invalid target cell');integer(example['digit'],1,9,'Invalid target digit')
    q=[example['cell']//9,example['cell']%9,example['digit']]
    require(scenario.get('grid') == example.get('grid') and scenario.get('style') == 'chill' and
            scenario.get('setup') == [] and scenario.get('final',[]) == [],'Original Chill/no-setup intent required')
    intent = scenario['presentation']['choiceReveal']
    intent_duration=scenario['presentation']['duration']
    integer(intent_duration,1,3600000,'Invalid intended presentation duration')
    require(timeline['durationMs'] >= intent_duration,'Actual timeline truncates intended presentation')
    premise(intent['frames'],intent['labels'])
    integer(intent['start'],500,500,'Original requested reveal time required')
    frames = scenario['frames']
    require(type(frames) is list and all(type(f) is dict for f in frames),'Invalid intent frames')
    effects=[f for f in frames if f.get('do') not in ['hover','depart','hide']]
    require(len(effects) == 1,'Exactly one intended forced action required')
    effect=effects[0]
    require(effect.get('do') == 'tap' and type(effect.get('count')) is int and effect['count'] == 2 and
            effect.get('at') == {'part':'cell','cell':q[:2]},'Preserve one cell-center double tap')
    vectors([effect['at']['cell']],2,[(0,8),(0,8)],'Typed target coordinates required')
    integer(effect.get('time'),8100,3600000,'Intended forced fill cannot precede 8100ms')

    reveal=timeline['reveal']
    exact(reveal,{'requestedStartMs','actualStartUs','actualEndUs','frames','labels'},'Invalid actual reveal schema')
    integer(reveal['requestedStartMs'],500,500,'Requested reveal intent changed')
    for field in ['actualStartUs','actualEndUs']:integer(reveal[field],0,end,'Invalid actual reveal time')
    require(reveal['actualStartUs'] >= 500000 and reveal['actualEndUs']-reveal['actualStartUs'] >= 500000,'Actual premise needs 500ms viewing')
    premise(reveal['frames'],reveal['labels'])
    require(reveal['frames'] == intent['frames'] and reveal['labels'] == intent['labels'],'Actual premise differs from intended premise')
    actions=timeline['actions']
    require(type(actions) is list and 2 <= len(actions) <= 325,'Status prefix plus one forced action required')
    previous=0
    for index,action in enumerate(actions):
        force=index == len(actions)-1
        exact(action,{'op','startUs','endUs','choice'} if force else
              {'op','startUs','endUs','statusIndex','frames','labels'},'Invalid physical action schema')
        require(action['op'] == ('forcedDoubleTap' if force else 'statusTap'),'Only status prefix and one forced double tap allowed')
        integer(action['startUs'],previous,end,'Physical actions must be ordered')
        integer(action['endUs'],action['startUs']+1,end,'Physical action needs positive duration')
        previous=action['endUs']
        if force:
            vectors([action['choice']],3,[(0,8),(0,8),(1,9)],'Typed forced choice required')
            require(action['choice'] == q and action['startUs'] >= max(8100000,effect['time']*1000,reveal['actualEndUs']),'Forced input precedes intent/reveal or fills another cell')
        else:
            integer(action['statusIndex'],0,323,'Invalid actual status index')
            premise(action['frames'],action['labels'])
    chosen=actions[-2];fill=actions[-1]
    require(chosen['frames'] == reveal['frames'] and chosen['labels'] == reveal['labels'] and
            chosen['startUs'] <= reveal['actualStartUs'] <= chosen['endUs'] <= reveal['actualEndUs'],'Actual reveal must come from final physical status tap')

    checkpoints=timeline['checkpoints']
    require(type(checkpoints) is list and len(checkpoints) == 3,'Three actual checkpoints required')
    for checkpoint,phase in zip(checkpoints,CAPTURE_PHASES):
        exact(checkpoint,{'phase','timeUs','state'},'Invalid checkpoint schema')
        require(checkpoint['phase'] == phase,'Ordered initial/reveal/postFill checkpoints required')
        integer(checkpoint['timeUs'],0,end,'Invalid checkpoint time')
        _snapshot(checkpoint['state'],integer,require)
    initial,shown,post=checkpoints
    require(initial['timeUs'] == 0 and initial['timeUs'] <= actions[0]['startUs'] and
            chosen['endUs'] <= shown['timeUs'] <= reveal['actualEndUs'] and
            fill['endUs'] <= post['timeUs'] <= end,'Checkpoint outside actual action window')
    require(canonical_sha256(initial['state']) == canonical_sha256(shown['state']),'Status reveal must not change boards/history')
    before=initial['state']['boards'][0];after=post['state']['boards'][0]
    require(initial['state']['canUndo'] is False and before['singles'] > 0,'Fresh initial forced history required')
    grid=example['grid'];require(type(grid) is str and re.fullmatch('[0-9]{81}',grid) is not None,'Invalid original clues')
    raw=[int(c)-1 for c in grid]
    require(before['fills'] == raw and before['status'] == 'definite','Initial checkpoint must be raw Definite original')
    require(raw[example['cell']] == -1,'Forced target already filled')
    expected=list(raw);expected[example['cell']]=example['digit']-1
    require(after['fills'] == expected,'Post checkpoint must change only the intended fill')
    require(after['status'] in ['definite','dilemma','solved'],'Invalid post-fill board status')
    require((after['status'] == 'solved') == (-1 not in after['fills']),'Post-fill solved status differs from actual fills')
    require(post['state']['canUndo'] is True and post['state']['canRedo'] is False and post['state']['redo'] is None,'Forced fill must leave ordinary fresh history')
    return timeline


def _snapshot(state, integer, require):
    require(type(state) is dict and set(state) == {'boards','boardCount','canUndo','canRedo','redo','displaySlot'},'Invalid checkpoint state schema')
    require(type(state['boards']) is list and len(state['boards']) == 1,'Forced production needs one actual board')
    for name in ['boardCount','displaySlot']:integer(state[name],1 if name == 'boardCount' else 0,1 if name == 'boardCount' else 0,'Invalid checkpoint board identity')
    require(type(state['canUndo']) is bool and type(state['canRedo']) is bool,'Typed history flags required')
    # Initial/reveal equality binds all history fields; there are no redo inputs.
    require(state['canRedo'] is False and state['redo'] is None,'Unexpected redo history')
    b=state['boards'][0]
    require(type(b) is dict and set(b) == {'slot','host','overlays','fills','notes','status','valid','singles','warnings','crowdedConstraints','starvingConstraints','uniquenessGroups'},'Invalid actual board schema')
    integer(b['slot'],0,0,'Invalid board slot');require(b['host'] is None,'Root board must not have a host')
    require(b['overlays'] == [] and type(b['overlays']) is list and b['valid'] is True,'No overlay/invalid board permitted')
    require(type(b['fills']) is list and len(b['fills']) == 81,'81 actual fills required')
    for value in b['fills']:integer(value,-1,8,'Typed actual fills required')
    require(type(b['notes']) is list and len(b['notes']) == 729 and all(type(v) is bool for v in b['notes']),'729 actual boolean notes required')
    integer(b['singles'],0,729,'Invalid singles count')
    require(type(b['warnings']) is dict and set(b['warnings']) == {'starving','crowded','uniqueness','conflict','warningCells','conflictGroups'},'Exact warning counters required')
    for value in b['warnings'].values():integer(value,0,0,'Forced production must be warning free')
    for key in ['crowdedConstraints','starvingConstraints','uniquenessGroups']:
        require(type(b[key]) is list and b[key] == [],'Unexpected warning groups')
