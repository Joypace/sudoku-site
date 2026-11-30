"""Portable recorded-story contract; owning Naked Pair math runs separately.

No solver, candidate engine or SDK replay. Private admission authenticates the
native producer, real reveal stops, SINGLE status and exact Core checkpoints.
"""
import copy
import hashlib
import json
import re


def canonical_sha256(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def validate(scenario,example,source,require):
    def exact(v,keys,why):require(type(v) is dict and set(v)==set(keys),why)
    def integer(v,lo,hi,why):require(type(v) is int and lo<=v<=hi,why)
    def same(a,b):return canonical_sha256(a)==canonical_sha256(b)
    def vectors(v,n,bounds,why):
        require(type(v) is list and bool(v),why)
        for q in v:
            require(type(q) is list and len(q)==n,why)
            for x,(lo,hi) in zip(q,bounds):integer(x,lo,hi,why)
    def choice(q):vectors([q],2,[(0,80),(1,9)],'Typed canonical choice required')
    def premise(frames,labels):
        vectors(frames,4,[(0,8),(0,8),(1,9),(1,9)],'Typed reveal frames required')
        require(all(r+h<=9 and c+w<=9 for r,c,h,w in frames),'Reveal outside board')
        vectors(labels,3,[(0,8),(0,8),(1,9)],'Typed reveal labels required')
    def snapshot(s):
        exact(s,{'boards','boardCount','displaySlot','canUndo','canRedo','redo'},'Exact snapshot schema required')
        integer(s['boardCount'],1,3,'Typed board count required')
        require(type(s['boards']) is list and len(s['boards'])==s['boardCount'],'Snapshot board count differs')
        slots=[]
        for b in s['boards']:
            exact(b,{'slot','host','overlays','fills','notes','status','valid','singles','warnings','crowdedConstraints','starvingConstraints','uniquenessGroups'},'Exact board snapshot required')
            integer(b['slot'],0,2,'Typed board slot required');slots.append(b['slot'])
            require(b['host'] is None or type(b['host']) is int and b['host']==0,'Typed host required')
            require(type(b['overlays']) is list,'Typed overlays required')
            for slot in b['overlays']:integer(slot,1,2,'Typed overlay slot required')
            require(len(b['overlays'])==len(set(b['overlays'])),'Duplicate overlay')
            require(type(b['fills']) is list and len(b['fills'])==81,'81 actual fills required')
            for v in b['fills']:integer(v,-1,8,'Typed fills required')
            require(type(b['notes']) is list and len(b['notes'])==729 and all(type(v) is bool for v in b['notes']),'729 boolean notes required')
            require(b['valid'] is True and b['status'] in ['dilemma','definite','solved'],'Every recorded guest/prefix must remain valid')
            integer(b['singles'],0,729,'Typed singles count required')
            require((b['status']=='definite')==(b['singles']>0),'Recorded status/singles disagree')
            require((b['status']=='solved')==(-1 not in b['fills']),'Recorded solved status/fills disagree')
            exact(b['warnings'],{'starving','crowded','uniqueness','conflict','warningCells','conflictGroups'},'Exact warning counters required')
            for v in b['warnings'].values():integer(v,0,0,'Warning-free trials required')
            for k in ['crowdedConstraints','starvingConstraints','uniquenessGroups']:require(type(b[k]) is list and b[k]==[],'Unexpected warning groups')
        require(slots==list(range(s['boardCount'])),'Ordered unique contiguous board slots required')
        integer(s['displaySlot'],0,s['boardCount']-1,'Typed occupied display slot required')
        require(type(s['canUndo']) is bool and s['canRedo'] is False and s['redo'] is None,'Typed fresh history without redo required')
    t=source.get('productionTimeline')
    exact(t,{'schema','scenarioSHA256','durationMs','actions','reveals','checkpoints'},'Exact pair timeline required')
    integer(t['schema'],1,1,'Unsupported pair timeline schema')
    require(example.get('slug')=='naked-pair','Naked Pair timeline only')
    require(type(example.get('productionTimelineSHA256')) is str and re.fullmatch('[a-f0-9]{64}',example['productionTimelineSHA256']) is not None,'Pair timeline anchor required')
    try:digest=canonical_sha256(t)
    except (TypeError,ValueError):require(False,'Invalid canonical timeline JSON');return
    require(digest==example['productionTimelineSHA256'],'Pair timeline anchor mismatch')
    require(type(t['scenarioSHA256']) is str and re.fullmatch('[a-f0-9]{64}',t['scenarioSHA256']) is not None and t['scenarioSHA256']==example.get('scenarioSHA256'),'Original scenario anchor mismatch')
    integer(t['durationMs'],1,3600000,'Typed actual duration required');end=t['durationMs']*1000
    grid=example['grid'];require(type(grid) is str and re.fullmatch('[0-9]{81}',grid) is not None,'Original grid required')
    require(scenario.get('grid')==grid and scenario.get('style')=='chill' and scenario.get('setup')==[] and scenario.get('final',[])==[],'Original Chill/no hidden setup required')
    duration=scenario['presentation']['duration'];integer(duration,1,3600000,'Typed original duration required')
    pair=example['pair'];require(type(pair) is list and len(pair)==2,'Two pair cells required')
    for i in pair:integer(i,0,80,'Typed pair cells required')
    require(len(set(pair))==2,'Distinct pair cells required')
    digits=example['digits'];require(type(digits) is list and len(digits)==2,'Two pair digits required')
    for d in digits:integer(d,1,9,'Typed pair digits required')
    require(len(set(digits))==2,'Distinct pair digits required')
    branches=example['branches'];require(type(branches) is list and len(branches)==2,'Two owning branches required')
    for branch in branches:
        require(type(branch) is list and len(branch)==2,'One guess plus one named partner required')
        for q in branch:choice(q)
    targets=example['targets'];require(type(targets) is list and bool(targets),'Complete owning targets required')
    for q in targets:choice(q)
    require(len({tuple(q) for q in targets})==len(targets),'Duplicate targets')
    expected={'initialStatus':'dilemma','boards':3,'overlays':[[1,0],[2,0]],'validSlots':[0,1,2],
              'slotFills':[[slot,i//9,i%9,d] for slot,branch in enumerate(branches,1) for i,d in branch],
              'notes':[[i//9,i%9,d,False] for i,d in targets],'fills':[[i//9,i%9,0] for i in pair]}
    require(type(scenario.get('expected')) is dict and all(k in scenario['expected'] and same(scenario['expected'][k],v) for k,v in expected.items()),'Owning expected-state contract differs')

    intent=[]
    for k,branch in enumerate(branches):
        if k:intent.append({'op':'select','slot':0})
        intent.extend([{'op':'copy','source':0,'target':k+1},{'op':'guess','slot':k+1,'choice':branch[0]},{'op':'forced','slot':k+1,'choice':branch[1]}])
    intent.extend([{'op':'select','slot':0},{'op':'overlay','source':1,'target':0},{'op':'overlay','source':2,'target':0}])
    intent.extend({'op':'strike','slot':0,'choice':q} for q in targets)
    frames=scenario['frames'];require(type(frames) is list and bool(frames),'Original physical grammar required')
    effects=[];last=-1
    for index,f in enumerate(frames):
        require(type(f) is dict and f.get('do') in ['hover','tap','down','move','ready','up','depart','hide'],'Unknown intended action')
        integer(f.get('time'),0,duration,'Typed intended frame time required');require(f['time']>=last,'Intended frame chronology');last=f['time']
        if f['do'] in ['tap','down']:effects.append((index,f))
    require(len(effects)==len(intent),'Owning semantic projection count differs')
    for event,(index,f) in zip(intent,effects):
        op=event['op'];at=f.get('at');require(type(at) is dict,'Intended physical target required')
        if op in ['copy','select']:
            require(f['do']=='tap' and type(f.get('count')) is int and f['count']==1,'Owning copy/select tap required')
            integer(at.get('slot'),1,3,'Typed intended slot required')
            require(at=={'part':'slot','slot':event.get('target',event.get('slot'))+1},'Owning copy/select target differs')
        elif op=='overlay':
            integer(at.get('slot'),1,3,'Typed overlay source required')
            require(f['do']=='down' and at=={'part':'slot','slot':event['source']+1},'Owning overlay source differs')
        else:
            q=event['choice'];vectors([at.get('cell')],2,[(0,8),(0,8)],'Typed intended cell required')
            require(at.get('part')=='cell' and at['cell']==[q[0]//9,q[0]%9],'Owning action cell differs')
            if op=='forced':require(f['do']=='tap' and type(f.get('count')) is int and f['count']==2,'Owning forced double tap required')
            else:
                require(f['do']=='down' and ('inputDelay' in f)==(op=='strike'),'Owning guess/strike differs')
                if op=='strike':require(type(f['inputDelay']) is int and f['inputDelay']==440,'Owning quick-note input delay differs')
        body=[]
        for v in frames[index+1:]:
            if v['do']=='depart':break
            body.append(v)
        else:require(False,'Missing owning depart boundary');return
        event['requestedTimeUs']=f['time']*1000;event['requestedEndUs']=v['time']*1000
        if op=='guess':require(any(x['do']=='ready' and type(x.get('digit')) is int and x['digit']==event['choice'][1] for x in body),'Owning founding digit differs')
        if op=='overlay':require(any(x['do']=='move' and same(x.get('at'),{'part':'slot','slot':1}) for x in body),'Owning overlay destination differs')
        if op in ['guess','strike']:
            moves=[x for x in body if x['do']=='move'];require(len(moves)==1,'One owning wheel move required')
            move=moves[0].get('at');require(type(move) is dict and move.get('part')=='cell' and same(move.get('cell'),at['cell']),'Owning wheel move target differs')
            offset=move.get('offset');require(type(offset) is list and len(offset)==2 and all(type(v) in [int,float] for v in offset),'Typed owning wheel offset required')
            sign=lambda v:(v>0)-(v<0)
            d=event['choice'][1];require([sign(v) for v in offset]==[(d-1)%3-1,(d-1)//3-1],'Owning wheel direction differs')

    actions=t['actions'];require(type(actions) is list and 2+len(intent)<=len(actions)<=648+len(intent),'Bounded status prefix and complete recipe required')
    checkpoints=t['checkpoints'];require(type(checkpoints) is list and len(checkpoints)==len(actions)+1,'Checkpoint for every physical action required')
    for cp in checkpoints:
        exact(cp,{'step','phase','timeUs','state'},'Exact action checkpoint required');integer(cp['step'],0,len(actions),'Typed checkpoint step required');integer(cp['timeUs'],0,end,'Typed checkpoint time required');snapshot(cp['state'])
    initial=checkpoints[0];raw=[int(c)-1 for c in grid]
    require(initial['step']==0 and initial['phase']=='initial' and initial['timeUs']==0,'Fresh initial checkpoint required')
    state=initial['state'];root=state['boards'][0]
    require(state['boardCount']==1 and state['displaySlot']==0 and state['canUndo'] is False and root['fills']==raw and root['status']=='dilemma' and root['singles']==0 and root['host'] is None and root['overlays']==[],'Initial raw settled Dilemma Root required')
    require(all(root['notes']),'Fresh prefilled literal notes required')
    episodes=t['reveals'];require(type(episodes) is list and len(episodes)==2,'Two real sequential pair-cell premises required')
    matchindices=[]
    for cell,episode in zip(pair,episodes):
        exact(episode,{'cell','frames','labels','observedStartUs','viewEndUs','matchedActionIndex'},'Exact reveal episode required')
        integer(episode['cell'],0,80,'Typed revealed cell required');integer(episode['matchedActionIndex'],0,len(actions)-1,'Typed matched action required')
        for key in ['observedStartUs','viewEndUs']:integer(episode[key],0,end,'Typed observed reveal time required')
        premise(episode['frames'],episode['labels'])
        require(episode['cell']==cell and episode['frames']==[[cell//9,cell%9,1,1]] and episode['labels']==[[cell//9,cell%9,d] for d in digits],'Actual pair-cell premise incomplete')
        a=actions[episode['matchedActionIndex']];require(a.get('op')=='statusTap','Reveal must bind a physical status tap')
        require(same(a.get('frames'),episode['frames']) and same(a.get('labels'),episode['labels']),'Reveal differs from its physical tap')
        integer(a.get('startUs'),0,end,'Typed matched tap start');integer(a.get('endUs'),0,end,'Typed matched tap end')
        require(a['startUs']<=episode['observedStartUs']<=a['endUs']<=episode['viewEndUs'] and episode['viewEndUs']-episode['observedStartUs']>=500000,'Pair premise needs 500ms observed viewing')
        matchindices.append(episode['matchedActionIndex'])
    require(matchindices[0]<matchindices[1] and episodes[0]['viewEndUs']<=episodes[1]['observedStartUs'],'Pair premises must be successive')
    shift=max(1,episodes[-1]['viewEndUs']-intent[0]['requestedTimeUs']+1);previous=0;semantic=0
    mutable={k:copy.deepcopy(v) for k,v in root.items() if k in ['slot','host','overlays','fills','notes']};expected_boards=[mutable];display=0;undo=False;prefix=0
    for index,(a,cp) in enumerate(zip(actions,checkpoints[1:])):
        require(type(a) is dict and type(a.get('op')) is str,'Typed physical operation required')
        op=a['op'];integer(a.get('startUs'),previous,end,'Physical action chronology');integer(a.get('endUs'),a['startUs']+1,end,'Positive physical duration required');previous=a['endUs']
        nextstart=actions[index+1].get('startUs') if index+1<len(actions) else end;integer(nextstart,a['endUs'],end,'Next action chronology')
        require(cp['step']==index+1 and cp['phase']==op and a['endUs']<=cp['timeUs']<=nextstart,'Checkpoint outside its action window')
        if op=='statusTap':
            exact(a,{'op','startUs','endUs','statusIndex','frames','labels','requestedTimeUs'},'Exact status input required')
            integer(a['statusIndex'],0,323,'Typed actual status index required');premise(a['frames'],a['labels'])
            require(semantic==0 and a['requestedTimeUs'] is None,'Only nonmutative opening status taps permitted');prefix+=1
            require(same(cp['state'],state),'Status tap must preserve full initial state/history')
            if index>matchindices[0]:require(a['startUs']>=episodes[0]['viewEndUs'],'Second cycle starts before first viewing ends')
            continue
        require(prefix==matchindices[1]+1 and a['startUs']>=episodes[-1]['viewEndUs'],'Mutative recipe precedes complete two-episode opening')
        require(semantic<len(intent),'Unexpected semantic operation');event=intent[semantic];semantic+=1
        keys=set(event)-{'requestedTimeUs','requestedEndUs'}
        exact(a,keys|{'requestedTimeUs','requestedEndUs','scheduleShiftUs','startUs','endUs','latenessUs'},'Exact semantic action required')
        require(same({k:a[k] for k in keys},{k:event[k] for k in keys}),'Owning semantic projection/order differs')
        for key in ['requestedTimeUs','requestedEndUs','scheduleShiftUs','latenessUs']:integer(a[key],0,3600000000,'Typed intent/stretch timing required')
        require(a['requestedTimeUs']==event['requestedTimeUs'] and a['requestedEndUs']==event['requestedEndUs'] and a['scheduleShiftUs']==shift,'Original action timing/stretch changed')
        require(0<=a['startUs']-event['requestedTimeUs']-shift<=33334 and a['latenessUs']==a['startUs']-event['requestedTimeUs']-shift,'Unexplained physical timing shift')
        shift+=max(0,a['endUs']-(event['requestedEndUs']+shift))
        if op=='copy':
            b=copy.deepcopy(expected_boards[0]);b['slot']=event['target'];expected_boards.append(b);display=event['target'];undo=True
        elif op=='select':display=event['slot']
        elif op in ['guess','forced']:
            slot=event['slot'];i,d=event['choice'];require(expected_boards[slot]['fills'][i]==-1,'Trial overwrites a clue/fill');expected_boards[slot]['fills'][i]=d-1
        elif op=='overlay':expected_boards[0]['overlays'].append(event['source']);expected_boards[event['source']]['host']=0;display=0
        elif op=='strike':i,d=event['choice'];require(expected_boards[0]['notes'][i*9+d-1] is True,'Repeated Root strike');expected_boards[0]['notes'][i*9+d-1]=False
        actual=cp['state'];require(actual['boardCount']==len(expected_boards) and actual['displaySlot']==display and actual['canUndo'] is undo,'Actual tray/display/history differs from recipe')
        for b,wanted in zip(actual['boards'],expected_boards):require(same({k:b[k] for k in wanted},wanted),'Actual fills/notes/overlay differ from exact recipe')
    require(semantic==len(intent),'Incomplete pair recipe')
    require(end>=duration*1000+shift and end>=previous+3000000,'Original inspection gaps/final duration shortened')
    return t
