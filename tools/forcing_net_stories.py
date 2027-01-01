"""Show the necessary join, while all later placements remain ordinary forced fills."""
import json
name=lambda i:f'row {i//9+1}, column {i%9+1}'
def unit(n):return f'row {n+1}'if n<9 else f'column {n-8}'if n<18 else ['top-left','top-centre','top-right','middle-left','centre','middle-right','bottom-left','bottom-centre','bottom-right'][n-18]+' box'
def build(e,number,*,context,earlier,chains,proof,motion,als,board_model):
 g,cs,cases=proof.validate(e,context=context,earlier=earlier,chains=chains,board_model=board_model);p=e['pattern'];stem=p['stem'];m=motion.Motion();views=[];checks=[{'time':2500,'state':e['coreCheckpoints']['initial']}]
 m.cue('The lit notes show the starting choices and the places where their effects will meet.',motion.BOARD,3600,mark=False)
 m.cue(f"This cell has {', '.join(map(str,sorted(cs[stem])))}. Try every note; one must be right.",motion.cell(stem),3400)
 shown=set()
 for case in cases:
  for node in case[1:]:
   if len(node['parents'])<2:continue
   key=json.dumps({k:v for k,v in node.items()if k not in['parents','choice']},sort_keys=True)
   if key in shown:continue
   shown.add(key);i,d=node['choice']
   if node['kind']=='cell':m.cue(f"Watch {name(i)}: its other notes ({', '.join(str(x)for j,x in node['removed'])}) must go before {d} is forced.",motion.cell(i),3600)
   else:m.cue(f"Initially, {d} has {len(node['removed'])+1} places in {unit(node['unit'])}. Watch the earlier entries rule out the other places.",motion.group([i,*[j for j,x in node['removed']]]),3600)

 for k,case in enumerate(cases,1):
  if k>1:m.tap(motion.slot(1))
  m.cue('Make a fresh copy of the original.',motion.slot(k+1),1200);m.tap(motion.slot(k+1));i,d=case[0]['choice'];m.cue(f"{('First','Second','Third','Fourth')[k-1]} copy: suppose {name(i)} IS {d}.",motion.cell(i),2800);m.fill(i,d)
  for node in case[1:]:
   i,d=node['choice'];parents=[case[j]['choice']for j in node['parents']]
   if len(parents)>=2:
    text=' and '.join(str(value)+' at '+name(cell)for cell,value in parents);m.cue(f'These entries are needed together: {text}.',motion.group([cell for cell,value in parents]),4200)
   if node['kind']=='cell':reason=f"The other notes ({', '.join(str(x)for j,x in node['removed'])}) are gone at {name(i)}. Only {d} remains."
   else:reason=f'{unit(node["unit"]).capitalize()} has lost the other places for {d}. Only {name(i)} remains.'
   m.cue(reason,motion.cell(i),3400,mark=False);before=m.now;m.tap(motion.cell(i),2);assert not any(f['start']<m.now and f['start']+f['duration']>before for f in m.focus),'No editorial highlight during a forced fill'
  z=p['targets'][0][1];m.cue(f'This copy rules out the outside {z}. The other starting choices must do the same.',motion.group([i for i,d in p['targets']]),3400);views.append(m.now-250);checks.append({'time':views[-1],'state':e['coreCheckpoints'][f'copy-{k}-result']});m.now+=800
 m.tap(motion.slot(1))
 for i,d in p['targets']:m.cue(f'On the original, cross out {d} at {name(i)}.',motion.cell(i),2800);m.strike(i,d)
 m.cue('Keep the other notes.',motion.BOARD,2800,mark=False);checks.append({'time':m.now-200,'state':e['coreCheckpoints']['final']});natural=context._intermediate._candidates(g);removed={tuple(q)for w in e['startingCleanup']for q in w['eliminations']}|set(map(tuple,p['targets']));expected={'initialStatus':'dilemma','boards':len(cases)+1,'overlays':[],'validSlots':list(range(len(cases)+1)),'slotFills':[[k,node['choice'][0]//9,node['choice'][0]%9,node['choice'][1]]for k,case in enumerate(cases,1)for node in case],'fills':[[i//9,i%9,d]for i,d in enumerate(g)],'notes':[[i//9,i%9,d,(i,d)not in removed]for i in sorted(natural)for d in sorted(natural[i])]};data=motion.pack(f'Forcing Net example {number}',e['grid'],m,expected,(e['frames'],e['labels']));data['setup']=als.starting_setup(e);data['presentation']['trialFrames']=views;data['presentation']['searchCheckpoints']=checks;return data

def validate_story(data,e,**kwargs):
 expected=build(e,**kwargs);kwargs['context']._intermediate._require(json.dumps(data,sort_keys=True,separators=(',',':'))==json.dumps(expected,sort_keys=True,separators=(',',':')),'Every dependency, forced fill and explanatory highlight must match the proved net')
