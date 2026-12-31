"""Follow actual two-place links; never highlight during a forced fill."""
import json
name=lambda i:f'row {i//9+1}, column {i%9+1}'
def unit(n):return f'row {n+1}'if n<9 else f'column {n-8}'if n<18 else ['top-left','top-centre','top-right','middle-left','centre','middle-right','bottom-left','bottom-centre','bottom-right'][n-18]+' box'
def pair_text(s):
 if s['kind']=='cell':return f"{name(s['cell']).capitalize()} has only {s['digits'][0]} and {s['digits'][1]}."
 a,z=s['cells'];return f"In {unit(s['unit'])}, {s['digit']} fits only at {name(a)} and {name(z)}."
def build(e,number,*,context,earlier,proof,motion,als):
 g,cs,copies=proof.validate(e,context=context,earlier=earlier);b=context._intermediate;m=motion.Motion();p=e['pattern'];stem=p['stem'];targets=p['targets'];checkpoints=[{'time':2500,'state':e['coreCheckpoints']['initial']}];views=[];ordinals=['First','Second','Third','Fourth']
 m.cue('The lit notes show linked two-place choices. Follow those links to see which note cannot stay.',motion.BOARD,3600,mark=False)
 if e['mode']=='verity':m.cue(f"This cell has {', '.join(map(str,sorted(cs[stem])))}. One must be right, so check every choice.",motion.cell(stem),3400)
 else:m.cue(f"We will test {targets[0][1]} at {name(targets[0][0])}, then follow the links backwards.",motion.cell(targets[0][0]),3400)
 seen=set()
 for t in p['trials']:
  for link in t['links']:
   s=link['strong'];key=json.dumps(s,sort_keys=True)
   if key in seen:continue
   seen.add(key);cells=[s['cell']]if s['kind']=='cell'else s['cells'];m.cue(pair_text(s),motion.group(cells),3400)
 for k,copy in enumerate(copies,1):
  if k>1:m.tap(motion.slot(1))
  m.cue('Make a fresh copy of the original.',motion.slot(k+1),1200);m.tap(motion.slot(k+1));start=copy['events'][0]['choice'];m.cue(f'{ordinals[k-1]} copy: suppose {name(start[0])} IS {start[1]}.',motion.cell(start[0]),2800);m.fill(*start)
  for j,event in enumerate(copy['events'][1:],1):
   i,d=event['choice']
   if e['mode']=='verity':
    link=p['trials'][k-1]['links'][j-1];off=link['off'];s=link['strong'];reason=f"{off[1]} is out at {name(off[0])}. "+(f'Its other note is {d}.'if s['kind']=='cell'else f'{unit(s["unit"]).capitalize()} now needs {d} at {name(i)}.')
   else:
    link=next(q for q in p['trials'][event['reverseChain']]['links']if q['off']==event['choice']);on=link['on'];s=link['strong'];reason=f"{on[1]} is out at {name(on[0])}. "+(f'Its other note is {d}.'if s['kind']=='cell'else f'{unit(s["unit"]).capitalize()} now needs {d} at {name(i)}.')
   m.cue(reason,motion.cell(i),3400,mark=False);before=m.now;m.tap(motion.cell(i),2);assert not any(f['start']<m.now and f['start']+f['duration']>before for f in m.focus),'No editorial highlight during a forced fill'
  if e['mode']=='verity':
   z=targets[0][1];m.cue(f'This chain puts {z} where it sees the other {z}. That outside note is gone on this copy.',motion.group([i for i,d in targets]),3200)
  else:
   w=copy['expectedWarning']['crowded'][0];a,z=w['choices'];m.cue(f'{unit(w["constraint"][1]+(0 if w["constraint"][0]==1 else 9 if w["constraint"][0]==2 else 18)).capitalize()} now needs {a[1]} twice. The App marks {name(a[0])} and {name(z[0])}.',motion.group([a[0],z[0]]),4200)
   m.cue(f'Those two entries cannot both be used, so the starting {start[1]} is wrong.',motion.group([a[0],z[0]]),3200)
  views.append(m.now-250);checkpoints.append({'time':views[-1],'state':e['coreCheckpoints'][f'copy-{k}-result']});m.now+=800
 m.tap(motion.slot(1))
 for i,d in targets:m.cue(f'On the original, cross out {d} at {name(i)}.',motion.cell(i),2800);m.strike(i,d)
 m.cue('Keep the other notes.',motion.BOARD,2800,mark=False);checkpoints.append({'time':m.now-200,'state':e['coreCheckpoints']['final']});natural=b._candidates(g);removed={tuple(q)for step in e['startingCleanup']for q in step['eliminations']}|set(map(tuple,targets));valid=[0]+[k for k,c in enumerate(copies,1)if not c['expectedWarning']['crowded']and not c['expectedWarning']['starving']];expected={'initialStatus':'dilemma','boards':len(copies)+1,'overlays':[],'validSlots':valid,'slotFills':[[k,q['choice'][0]//9,q['choice'][0]%9,q['choice'][1]]for k,c in enumerate(copies,1)for q in c['events']],'fills':[[i//9,i%9,d]for i,d in enumerate(g)],'notes':[[i//9,i%9,d,(i,d)not in removed]for i in sorted(natural)for d in sorted(natural[i])]};data=motion.pack(f'Forcing Chain example {number}',e['grid'],m,expected,(e['frames'],e['labels']));data['setup']=als.starting_setup(e);data['presentation']['trialFrames']=views;data['presentation']['searchCheckpoints']=checkpoints;return data

def validate_story(data,e,**kwargs):
 expected=build(e,**kwargs);kwargs['context']._intermediate._require(json.dumps(data,sort_keys=True,separators=(',',':'))==json.dumps(expected,sort_keys=True,separators=(',',':')),'Every chain step, warning, starting note and highlight must match the proof')
