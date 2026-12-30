"""Follow each locked group's link; never fill an unrelated single."""
import json
name=lambda i:f'row {i//9+1}, column {i%9+1}'
letters='ABCD'

def build(e,number,*,base,als,motion,proof,quality,prior,starting,warning,unique_root):
 g,cs=proof.validate(e,base=base,quality=quality,prior=prior,starting=starting,warning=warning,unique_root=unique_root);proof.validate_checkpoints(e,base=base);p=e['pattern'];z=p['z'];groups=p['groups'];m=motion.Motion()
 m.cue('The lit notes form four groups. Each has one more number than it has cells.',motion.BOARD,3600,mark=False)
 views=[];checkpoints=[{'time':2500,'state':e['coreCheckpoints']['initial']}]
 for k,q in enumerate(groups):
  n=len(q['cells']);m.cue(f"Group {letters[k]}: {n} {'cell'if n==1 else'cells'}, with {', '.join(map(str,q['digits']))} between them.",motion.group(q['cells']),3200)
 for k,x in enumerate(p['links']):m.cue(f'Every {x} in group {letters[k]} sees every {x} in group {letters[k+1]}. Both groups cannot use {x}.',motion.group(sorted(groups[k]['cells']+groups[k+1]['cells'])),3400)
 m.cue(f'The outside cell sees every {z} in A and D. One of those groups must use {z}.',motion.group([i for i,d in e['targets']]),3200)
 for k,t in enumerate(e['trials'],1):
  if k>1:m.tap(motion.slot(1))
  m.cue('Copy the original for the next case.',motion.slot(k+1),1200);m.tap(motion.slot(k+1));ordinal=('First','Second','Third','Fourth')[k-1]
  if t['meaning']=='Z in first group':
   i,d=t['events'][0]['choice'];m.cue(f'{ordinal} copy: group A uses {z} at {name(i)}.',motion.cell(i),2600);m.fill(i,d)
   m.cue(f'This {z} sees the outside cell. Its {z} is already gone on this copy.',motion.group([j for j,d in e['targets']]),2600)
  else:
   m.cue(f'{ordinal} copy: suppose group A has NO {z}. Cross out all its {z} notes on this copy.',motion.group(groups[0]['cells']),3400)
   for event in t['events']:
    if event.get('role')=='stated-group-assumption':m.strike(*event['choice'])
   for a,x in enumerate(p['links']):
    lost=z if a==0 else p['links'][a-1];digits=[d for d in groups[a]['digits']if d!=lost];n=len(groups[a]['cells'])
    m.cue(f"Group {letters[a]} lost {lost}. Its {n} {'cell must'if n==1 else'cells must'} use {', '.join(map(str,digits))}, including {x}.",motion.group(groups[a]['cells']),3400)
    m.cue(f'Every {x} here sees the {x} notes in {letters[a+1]}. Cross those out on this copy.',motion.group(groups[a+1]['cells']),2600)
    for event in t['events']:
     if event.get('becauseLockedGroup')==a:
      i,d=event['choice'];m.cue(f'Remove {d} from {name(i)} on this copy.',motion.cell(i),1500);m.strike(i,d)
   digits=[d for d in groups[3]['digits']if d!=p['links'][-1]];m.cue(f"Group D now must use {', '.join(map(str,digits))}, including {z}. The outside cell sees all of its {z} places.",motion.group(groups[3]['cells']),3600)
   for event in t['events']:
    if event.get('becauseLockedGroup')==3:
     i,d=event['choice'];m.cue(f'Remove {d} from {name(i)} on this copy.',motion.cell(i),2000);m.strike(i,d)
   m.cue(f'Group D uses {z}, so the outside note is gone in this case too.',motion.group(groups[3]['cells']),2500)
  views.append(m.now+650);checkpoints.append({'time':views[-1],'state':e['coreCheckpoints'][f'copy-{k}-result']});m.now+=900
 m.tap(motion.slot(1));m.cue(f'Group A either has {z}, or has no {z} and makes D use it. Every case removes the outside {z}.',motion.group(sorted(groups[0]['cells']+groups[3]['cells'])),3600)
 for i,d in e['targets']:m.cue(f'On the original, cross out {d} in {name(i)}.',motion.cell(i),2400);m.strike(i,d)
 m.cue('Keep the other notes.',motion.BOARD,2800);checkpoints.append({'time':m.now-200,'state':e['coreCheckpoints']['final']})
 natural=base._candidates(g);removed={tuple(q)for w in e['startingCleanup']for q in w['eliminations']}|set(map(tuple,e['targets']));count=len(e['trials'])
 expected={'initialStatus':'dilemma','boards':count+1,'overlays':[],'validSlots':list(range(count+1)),'slotFills':[[k,i//9,i%9,d]for k,t in enumerate(e['trials'],1)for event in t['events']if event['op']=='guess'for i,d in[event['choice']]],'fills':[[i//9,i%9,d]for i,d in enumerate(g)],'notes':[[i//9,i%9,d,(i,d)not in removed]for i in sorted(natural)for d in sorted(natural[i])]}
 data=motion.pack(f'ALS Chain example {number}',e['grid'],m,expected,(e['frames'],e['labels']));data['setup']=als.starting_setup(e);data['presentation']['trialFrames']=views;data['presentation']['searchCheckpoints']=checkpoints;return data

def validate_story(data,e,**kwargs):
 expected=build(e,**kwargs);encode=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False);kwargs['base']._require(encode(data)==encode(expected),'Only the stated first-group cases and the named locked-group links may appear; no hidden fills, notes, warnings or extra guesses')
