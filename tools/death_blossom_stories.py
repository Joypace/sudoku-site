"""Show the central choice locking its own group, rather than following singles."""
import json
name=lambda i:f'row {i//9+1}, column {i%9+1}'

def build(e,number,*,base,als,motion,proof,quality,prior,starting,four,warning,unique_root):
 g,cs=proof.validate(e,base=base,quality=quality,prior=prior,starting=starting,four=four,warning=warning,unique_root=unique_root);proof.validate_checkpoints(e,base=base);p=e['pattern'];stem=p['stem'];z=p['z'];m=motion.Motion();letters='ABCD'
 m.cue('The lit notes connect one cell to several small groups. Each choice locks its matching group.',motion.BOARD,3600,mark=False)
 checkpoints=[{'time':2500,'state':e['coreCheckpoints']['initial']}];views=[]
 m.cue(f"This cell can be {', '.join(map(str,sorted(cs[stem])))}. We need a group for every choice.",motion.cell(stem),3200)
 for k,petal in enumerate(p['petals']):
  q=petal['group'];n=len(q['cells']);d=petal['link'];m.cue(f"Group {letters[k]}: {n} {'cell'if n==1 else'cells'}, with {', '.join(map(str,q['digits']))} between them.",motion.group(q['cells']),3200)
  m.cue(f'Every {d} in group {letters[k]} sees the central cell. Choosing {d} there removes it from this group.',motion.group([stem,*q['cells']]),3400)
 m.cue(f'Every group contains {z}. The outside cell sees every place for {z} in every group.',motion.group([i for i,d in e['targets']]),3200)
 for k,(petal,t)in enumerate(zip(p['petals'],e['trials']),1):
  if k>1:m.tap(motion.slot(1))
  m.cue('Copy the original for the next central choice.',motion.slot(k+1),1200);m.tap(motion.slot(k+1));d=petal['link'];q=petal['group'];ordinal=('First','Second','Third','Fourth')[k-1]
  m.cue(f'{ordinal} copy: suppose {name(stem)} IS {d}.',motion.cell(stem),2600);m.fill(stem,d)
  numbers=[x for x in q['digits']if x!=d];n=len(q['cells']);m.cue(f"Group {letters[k-1]} lost {d}. Its {n} {'cell must'if n==1 else'cells must'} use {', '.join(map(str,numbers))}, including {z}.",motion.group(q['cells']),3600)
  for i,x in e['targets']:
   m.cue(f'Every {z} in this group sees {name(i)}. Cross out its {z} on this copy.',motion.cell(i),3000);m.strike(i,x)
  m.cue(f'Group {letters[k-1]} must use {z}. This central choice rules out the outside {z}.',motion.group(q['cells']),2800);views.append(m.now-250);checkpoints.append({'time':views[-1],'state':e['coreCheckpoints'][f'copy-{k}-result']});m.now+=800
 m.tap(motion.slot(1));m.cue(f'One central choice must be right. In every case, a group must use {z} and rules out the outside {z}.',motion.cell(stem),3600)
 for i,d in e['targets']:m.cue(f'On the original, cross out {d} in {name(i)}.',motion.cell(i),2400);m.strike(i,d)
 m.cue('Keep the other notes.',motion.BOARD,2800,mark=False);checkpoints.append({'time':m.now-200,'state':e['coreCheckpoints']['final']})
 natural=base._candidates(g);removed={tuple(q)for w in e['startingCleanup']for q in w['eliminations']}|set(map(tuple,e['targets']));count=len(e['trials']);expected={'initialStatus':'dilemma','boards':count+1,'overlays':[],'validSlots':list(range(count+1)),'slotFills':[[k,stem//9,stem%9,t['assumption'][1]]for k,t in enumerate(e['trials'],1)],'fills':[[i//9,i%9,d]for i,d in enumerate(g)],'notes':[[i//9,i%9,d,(i,d)not in removed]for i in sorted(natural)for d in sorted(natural[i])]}
 data=motion.pack(f'Death Blossom example {number}',e['grid'],m,expected,(e['frames'],e['labels']));data['setup']=als.starting_setup(e);data['presentation']['trialFrames']=views;data['presentation']['searchCheckpoints']=checkpoints;return data

def validate_story(data,e,**kwargs):
 expected=build(e,**kwargs);encode=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False);kwargs['base']._require(encode(data)==encode(expected),'Every actual central note must lock its matching group; no hidden fills, unrelated guesses, missing cases or unproved strikes')
