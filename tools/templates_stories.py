"""Show every surviving template with actual native note reveals, without fills."""
import json


def build(e,number,*,context,starting,proof,motion,als):
    g,cs,patterns=proof.validate(e,context=context,starting=starting)
    d=e['digit'];m=motion.Motion();sequence=[]
    checks=[{'time':400,'state':e['coreCheckpoints']['initial']}]

    def show(cells,text,duration=2600):
        cells=sorted(set(cells))
        labels=[[i//9,i%9,d]for i in cells if d in cs.get(i,())]
        frames=[[i//9,i%9,1,1]for i in cells]
        at=m.now
        sequence.append({'start':at,'frames':frames,'labels':labels,
                         'frameCount':len(frames),'labelCount':len(labels)})
        m.cue(text,motion.group(cells),duration,mark=False)
        checks.append({'time':at+900,'state':e['coreCheckpoints']['initial']})

    places={i for i,ds in cs.items()if d in ds}|{i for i,x in enumerate(g)if x==d}
    show(places,f'The lit places are the given {d}s and every available {d} note.',3400)
    m.cue(f'A template puts {d} once in each row, column and box. It only checks this digit.',
          motion.BOARD,3800,mark=False)
    m.cue(f'Of 46,656 empty-board templates, {len(patterns)} fit these givens and notes. Here is every one.',
          motion.BOARD,4200,mark=False)
    for k,pattern in enumerate(patterns,1):
        show(pattern,f'Arrangement {k} of {len(patterns)}: one {d} in each row, column and box.')
    union=set().union(*map(set,patterns))
    show(union,f'These are all the places used by the {len(patterns)} arrangements. Every completion uses one of them.',4200)
    for i,value in e['targets']:
        show([i],f'This {value} at row {i//9+1}, column {i%9+1} is absent from every arrangement. Cross it out.',3600)
        m.strike(i,value)
    m.cue('Keep the other notes. These arrangements do not solve the other digits.',
          motion.BOARD,3200,mark=False)
    checks.append({'time':m.now-200,'state':e['coreCheckpoints']['final']})
    natural=context._intermediate._candidates(g)
    removed={tuple(q)for step in e['startingCleanup']for q in step['eliminations']}|set(map(tuple,e['targets']))
    expected={'initialStatus':'dilemma','boards':1,'overlays':[],'validSlots':[0],
              'slotFills':[],'fills':[[i//9,i%9,value]for i,value in enumerate(g)],
              'notes':[[i//9,i%9,value,(i,value)not in removed]
                       for i in sorted(natural)for value in sorted(natural[i])]}
    data=motion.pack(f'Templates example {number}',e['grid'],m,expected)
    data['setup']=als.starting_setup(e)
    data['presentation']['revealSequence']=sequence
    data['presentation']['searchCheckpoints']=checks
    data['presentation']['trialFrames']=[q['start']+900 for q in sequence]
    return data


def validate_story(data,e,**kwargs):
    expected=build(e,**kwargs)
    kwargs['context']._intermediate._require(
        json.dumps(data,sort_keys=True,separators=(',',':'))==json.dumps(expected,sort_keys=True,separators=(',',':')),
        'Show every template in order, exact native highlights/captions and no hidden fills')
