"""Show the two locked end groups emptying the middle pair, never generic search."""
import json
name=lambda i:f'row {i//9+1}, column {i%9+1}'

def build(e,number,*,base,als,motion,proof,quality,unique_root,events=None):
 g,cs=proof.validate(e,base=base,als=als,quality=quality,unique_root=unique_root);p=e['pattern'];z=p['z'];middle_kind=p['M']['unit'];m=motion.Motion();m.now=500
 m.cue('The lit notes form three small groups. Each has one more number than it has cells.',motion.BOARD,3600,mark=False)
 if events is None:events=[]
 events.append({'op':'inspect','checkpointLabel':'initial','time':2500})
 for key,label in [('A','A'),('M','middle'),('B','B')]:
  group=p[key];m.cue(f"Group {label}: {len(group['cells'])} cells, with {', '.join(map(str,group['digits']))} between them.",motion.group(group['cells']),3200)
 result_views=[]
 for k,t in enumerate(e['trials']):
  if k:m.tap(motion.slot(1));events.append({'op':'select','slot':0})
  m.cue('Copy the original to test this outside note.',motion.slot(k+2),1400);m.tap(motion.slot(k+2));events.append({'op':'copy','slot':k+1,'source':0})
  i,d=t['assumption'];ordinal=('First','Second','Third','Fourth')[k];m.cue(f'{ordinal} copy: suppose {name(i)} IS {d}.',motion.cell(i),2400);m.fill(i,d);events.append({'op':'guess','slot':k+1,'choice':[i,d]})
  for key,link in [('A',p['x']),('B',p['y'])]:
   group=p[key];digits=[d for d in group['digits']if d!=z];m.cue(f"Group {key} lost {z}. Its {len(group['cells'])} cells must use {', '.join(map(str,digits))}, including {link}.",motion.group(group['cells']),3600)
   m.cue(f'Every {link} here sees its places in the middle. Remove those middle notes.',motion.group(p['M']['cells']),2800)
   for event in t['events']:
    if event['op']=='strike'and event['becauseLockedGroup']==key:
     j,d=event['choice'];m.cue(f'Remove {d} from {name(j)} on this copy.',motion.cell(j),1600);m.strike(j,d);events.append({'op':'strike','slot':k+1,'choice':[j,d]})
  last=next(d for d in p['M']['digits']if d not in [p['x'],p['y']]);m.cue(f'Both middle cells now need {last}. They share a {middle_kind}, so this cannot work.',motion.group(p['M']['cells']),3600)
  result_views.append(m.now+650);events.append({'op':'inspect','checkpointLabel':f'copy-{k+1}-result','time':result_views[-1]});m.now+=900
 m.tap(motion.slot(1));events.append({'op':'select','slot':0})
 m.cue('Those middle cross-outs were only part of the failed test. Keep those notes on the original.',motion.group(p['M']['cells']),3000)
 for i,d in e['targets']:
  m.cue(f'The copied test rules out {d} in {name(i)}. Cross it out here.',motion.cell(i),2400);m.strike(i,d);events.append({'op':'strike','slot':0,'choice':[i,d]})
 m.cue('Keep the other notes.',motion.BOARD,3000);events.append({'op':'inspect','checkpointLabel':'final','time':m.now-200})
 pre_removed={tuple(q)for w in e['startingCleanup']for q in w['eliminations']};natural=base._candidates(g);removed=pre_removed|set(map(tuple,e['targets']));warnings=[{'slot':k,'constraints':[q['constraint']for q in t['expectedWarning']['crowded']]}for k,t in enumerate(e['trials'],1)]
 expected={'initialStatus':'dilemma','boards':len(e['trials'])+1,'overlays':[],'validSlots':[0],'slotFills':[[k,i//9,i%9,d]for k,t in enumerate(e['trials'],1)for i,d in[t['assumption']]],'fills':[[i//9,i%9,d]for i,d in enumerate(g)],'notes':[[i//9,i%9,d,(i,d)not in removed]for i in sorted(natural)for d in sorted(natural[i])],'crowdedWarnings':warnings}
 data=motion.pack(f'ALS-XY-Wing example {number}',e['grid'],m,expected,(e['frames'],e['labels']));data['setup']=als.starting_setup(e);data['presentation']['trialFrames']=result_views
 if 'coreCheckpoints'in e:
  states=e['coreCheckpoints'];labels=[event['checkpointLabel']for event in events if'checkpointLabel'in event];base._require(set(states)==set(labels),'Every full-state checkpoint required');data['presentation']['searchCheckpoints']=[{'time':event['time'],'state':states[event['checkpointLabel']]}for event in events if'checkpointLabel'in event]
 return data

def validate_story(data,e,*,base,als,motion,proof,quality,unique_root,number):
 proof.validate(e,base=base,als=als,quality=quality,unique_root=unique_root);proof.validate_checkpoints(e,base=base,als=als)
 expected=build(e,number,base=base,als=als,motion=motion,proof=proof,quality=quality,unique_root=unique_root);encode=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
 base._require(encode(data)==encode(expected),'Only the stated outside assumption and named locked-group note removals may be recorded; no hidden cleanup, additional fills or discarded cases')
