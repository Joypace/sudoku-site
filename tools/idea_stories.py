"""Technique-first Multi-coloring and BUG+1 animations.

The published scenario must equal what these builders derive from the proved case.
"""
import json,math,importlib.util
from pathlib import Path

def _sibling(name):
 spec=importlib.util.spec_from_file_location('_idea_'+name,Path(__file__).with_name(name+'.py'))
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
multicoloring_idea=_sibling('multicoloring_idea');bug_pairing=_sibling('bug_pairing')

def cell(index,**extra):return {'part':'cell','cell':[index//9,index%9],**extra}
class Motion:
 def __init__(self):self.now=500;self.frames=[];self.captions=[];self.focus=[]
 def cue(self,text,target,duration=2000,mark=True):
  self.captions.append({'text':text,'start':self.now,'end':self.now+duration,'target':target});
  # a group gets one box per cell, never one rectangle that swallows its neighbours
  for one in[]if not mark else([{'part':'cell','cell':q}for q in target['cells']]if target['part']=='cells'else[target]):self.focus.append({'start':self.now,'duration':duration,'shape':'rect','target':one,'from':6,'to':2})
  self.now+=duration
 def tap(self,target,count=1):
  self.frames.extend([{'do':'hover','at':target,'time':self.now,'ms':350},{'do':'tap','at':target,'count':count,'time':self.now+500},{'do':'depart','time':self.now+1000,'ms':200},{'do':'hide','time':self.now+1200}]);self.now+=1350
 def fill(self,index,digit):
  r,c=divmod(digit-1,3);dx,dy=c-1,r-1
  if digit==5:raise ValueError('Outer-digit wheel recipe required')
  self.frames.extend([{'do':'hover','at':cell(index),'time':self.now,'ms':350},{'do':'down','at':cell(index),'time':self.now+500},{'do':'move','at':cell(index,offset=[1.2*dx,1.2*dy]),'time':self.now+580,'ms':450},{'do':'ready','digit':digit,'time':self.now+1100},{'do':'up','time':self.now+1800},{'do':'depart','time':self.now+2300,'ms':200},{'do':'hide','time':self.now+2500}]);self.now+=2700
 def overlay(self,slot):
  self.frames.extend([{'do':'hover','at':{'part':'slot','slot':slot},'time':self.now,'ms':400},{'do':'down','at':{'part':'slot','slot':slot},'time':self.now+550},{'do':'move','at':{'part':'slot','slot':1},'time':self.now+800,'ms':750},{'do':'up','time':self.now+1700},{'do':'depart','time':self.now+2100,'ms':200},{'do':'hide','time':self.now+2300}]);self.now+=2500
 def strike(self,index,digit):
  r,c=divmod(digit-1,3);dx,dy=c-1,r-1;scale=1.617/(math.sqrt(2) if dx and dy else 1)
  self.frames.extend([{'do':'hover','at':cell(index),'time':self.now,'ms':350},{'do':'down','at':cell(index),'time':self.now+500,'inputDelay':440},{'do':'move','at':cell(index,offset=[scale*dx,scale*dy]),'time':self.now+540,'ms':600},{'do':'up','time':self.now+1190},{'do':'depart','time':self.now+1700,'ms':200},{'do':'hide','time':self.now+1900}]);self.now+=2100

name=lambda i:f'row {i//9+1}, column {i%9+1}'
short=lambda i:f'row {i//9+1} column {i%9+1}'
group=lambda qs:{'part':'cells','cells':[[i//9,i%9]for i in sorted(qs)]}
BOARD={'part':'board'}
def slot(n):return {'part':'slot','slot':n}
def join(qs):
 s=[name(i)for i in qs];return s[0]if len(s)==1 else '; '.join(s[:-1])+' and '+s[-1]
def pack(title,grid,m,expected,reveal=None):
 pres={'duration':m.now+400,'captions':m.captions,'focus':m.focus,'bubbleSize':{'maxWidth':240,'minHeight':38}}
 if reveal:
  frames,labels=reveal;pres['choiceReveal']={'start':500,'frames':frames,'labels':labels}
  expected={**expected,'revealFrameCount':len(frames),'revealLabelCount':len(labels)}
 if pres['duration']>80000:pres['captureFrameMs']=80
 return {'schema':1,'title':title,'grid':grid,'style':'chill','setup':[],'camera':{'targets':[{'part':'tray'},{'part':'board'},{'part':'panel-row'}],'padding':.04},'frames':m.frames,'presentation':pres,'expected':expected}

COLOURS={'A':('blue','orange'),'B':('purple','green')}

def sees(i,j):return i!=j and(i//9==j//9 or i%9==j%9 or(i//27,i%9//3)==(j//27,j%9//3))

def multi(e,n,*,b,prior):
 p=e['pattern'];d=p['digit'];m=Motion();m.now=2900;a,z=e['touch'];A,B=p['components']
 if e['preparation']:
  m.cue('First, tidy the notes with easier steps.',BOARD,2400)
  for w in e['preparation']:
   qs=[i for i,x in w['eliminations']];digits=' and '.join(map(str,sorted({x for i,x in w['eliminations']})))
   m.cue(f'Remove {digits} here.',group(qs),1100)
   for i,x in w['eliminations']:m.strike(i,x)
 # the app's own digit highlight; the chain lines are added to the finished animation (chainLines)
 chip={'part':'chip','digit':d};lines=[];colouring=[]
 # the app lights a digit only while its panel key is held
 m.frames.extend([{'do':'hover','at':chip,'time':m.now,'ms':350},{'do':'down','at':chip,'time':m.now+500}])
 m.cue(f'Hold {d} to light up every place it can go.',chip,2600)
 for c,letter in((A,'A'),(B,'B')):
  lines.append({'kind':letter,'edges':c['edges'],'start':m.now})
  m.cue(f'Chain {letter}: each line joins the only two places for {d} in a row, column or box.',group(c['cells']),3400)
  m.cue(f'Of two cells a line joins, exactly one is {d}. So each step flips.',group(c['cells']),3400)
  one,two=COLOURS[letter]
  for k,(q,colour)in enumerate(zip(c['colors'],COLOURS[letter])):
   lead=f'Colour every other cell {colour}: 'if k==0 else f'Colour the cells in between {colour}: '
   colouring.append({'name':colour,'cells':sorted(q),'start':m.now})
   m.cue(lead+('this one.'if len(q)==1 else'these.'),group(q),2800)
  m.cue(f'In chain {letter}, either {one} is {d} or {two} is. Never both.',group(c['cells']),3000)
 if p['rule']=='type2':
  # draw both meetings: the one colour sees each colour of the other chain
  ai=next(k for k,q in enumerate(A['colors'])if a in q);bad=COLOURS['A'][ai];pairs=[]
  for half in B['colors']:
   pairs.append(next((i,j)for i in([a]if z in half else sorted(A['colors'][ai]))for j in([z]if z in half else sorted(half))if sees(i,j)))
  pairs.sort(key=lambda q:q!=(a,z))
  for k,(i,j)in enumerate(pairs):
   other=COLOURS['B'][next(n for n,half in enumerate(B['colors'])if j in half)]
   lines.append({'kind':'touch','edges':[[i,j]],'start':m.now})
   m.cue(f'This {bad} cell sees {other}.'if k==0 else f'And this {bad} cell sees {other}.',group([i,j]),2800)
  m.cue(f'Chain A makes the {bad} cells act as one. So together they see {COLOURS["B"][0]} and {COLOURS["B"][1]}.',group(A['colors'][ai]),4200)
  m.cue(f'{COLOURS["B"][0].capitalize()} or {COLOURS["B"][1]} is {d}. So {bad} cannot be. Check it on a copy.',group(A['colors'][ai]),3800)
 else:
  lines.append({'kind':'touch','edges':[[a,z]],'start':m.now})
  m.cue(f'These two see each other. At most one is {d}, maybe neither.',group([a,z]),3200)
 if p['rule']=='type1':
  ai=next(k for k,q in enumerate(A['colors'])if a in q);bi=next(k for k,q in enumerate(B['colors'])if z in q);halves=(A['colors'][1-ai],B['colors'][1-bi]);names=(COLOURS['A'][1-ai],COLOURS['B'][1-bi])
  m.cue(f'So at least one of {names[0]} and {names[1]} is {d}.',group(halves[0]+halves[1]),3400)
 for line in lines+colouring:line['end']=m.now
 m.frames.extend([{'do':'up','time':m.now},{'do':'depart','time':m.now+200,'ms':200},{'do':'hide','time':m.now+400}]);m.now+=700
 warnings=[]
 for k,c in enumerate(e['ideaCopies']):
  if k:m.tap(slot(1))
  m.cue('Copy the puzzle.',slot(k+2),1200);m.tap(slot(k+2))
  i,q=c['assumption']['choice']
  if p['rule']=='type1':
   # the whole colour is the assumption: show it once, then fill without further highlights
   m.cue(f'{"Suppose"if k==0 else"Now suppose"} {names[k]} is {d}. Fill every {names[k]} cell.',group(halves[k]),2400);said=m.captions[-1];m.fill(i,d)
   for link in c['links']:m.tap(cell(link['choice'][0]),2)
   said['end']=m.now
  else:
   m.cue(f'Suppose {short(i)} IS {d}.',group([i]),2400);m.fill(i,d)
   for link in c['links']:
    j,q=link['choice'];m.cue(f'Its partner is out, so {short(j)} is {q}.',group([j]),2400,mark=False);m.tap(cell(j),2)
  if not c['outcome']['state']['valid']:
   x,y=[q[0]for q in c['outcome']['witnesses'][0]['choices']]
   shared=('row','column','box')[c['outcome']['witnesses'][0]['constraint'][0]-1]
   m.cue(f'Now both {short(x)} and {short(y)} need {d}. They share a {shared}. Impossible.',group([x,y]),4200);m.now+=900;warnings.append(m.now-200)
  else:m.cue('See which notes this copy rules out.',group([i for i,x in e['targets']]),2600)
 m.tap(slot(1))
 for k in range(len(e['ideaCopies'])):m.overlay(k+2)
 # redraw both chains over the overlaid copies, then point from each excluded note to what it sees
 ai=next(k for k,q in enumerate(A['colors'])if a in q);bi=next(k for k,q in enumerate(B['colors'])if z in q)
 again=[{'kind':x['kind'],'edges':x['edges'],'start':m.now}for x in lines];paint=[{'name':x['name'],'cells':x['cells'],'start':m.now}for x in colouring];arrows=[]
 targets=group([i for i,x in e['targets']])
 if p['rule']=='type1':
  one,two=COLOURS['A'][1-ai],COLOURS['B'][1-bi]
  m.cue(f'Over both copies: at least one of {one} and {two} is {d}.',group(sorted(A['colors'][1-ai]+B['colors'][1-bi])),3600)
  for i,x in e['targets']:
   seen=[next(q for q in sorted(group_)if sees(i,q))for group_ in(A['colors'][1-ai],B['colors'][1-bi])]
   arrows.append({'from':i,'to':seen,'start':m.now})
   m.cue(f'This cell sees {one} and {two}, so it cannot be {x}.',cell(i),3800);m.cue(f'Cross out {x} in {short(i)}.',cell(i),1400);m.strike(i,x);arrows[-1]['end']=m.now
 else:
  one,two=COLOURS['B']
  for i,j in pairs:arrows.append({'from':i,'to':[j],'start':m.now})
  m.cue(f'Together, {bad} sees both {one} and {two}. One of those is {d}.',group(sorted({k for pair in pairs for k in pair})),4200)
  m.cue(f'So no {bad} cell can be {d}.',targets,3000)
  # a struck cell loses its colour square, so the cross-out stays visible
  struck={}
  for i,x in e['targets']:m.cue(f'Cross out {x} in {short(i)}.',cell(i),1400);struck[i]=m.now+600;m.strike(i,x)
  for x in arrows:x['end']=m.now
  lost=next(x for x in paint if x['name']==bad);paint.remove(lost)
  paint+=[{'name':bad,'cells':[i],'start':lost['start'],'end':struck.get(i,m.now)}for i in lost['cells']]
 for x in again+paint:x.setdefault('end',m.now)
 m.cue('Keep the other notes.',BOARD,2600)
 initial=multicoloring_idea.validate_preparation(e,b=b,prior=prior);natural=b._candidates(list(map(int,e['grid'])));removed=set(map(tuple,e['targets']))
 notes=[[i//9,i%9,x,x in initial[i]and(i,x)not in removed]for i in sorted(natural)for x in sorted(natural[i])]
 count=len(e['ideaCopies'])
 expected={'initialStatus':'dilemma','boards':count+1,'overlays':[[k,0]for k in range(1,count+1)],'validSlots':[0]+[k for k,c in enumerate(e['ideaCopies'],1)if c['outcome']['state']['valid']],
  'slotFills':[[k,i//9,i%9,x]for k,c in enumerate(e['ideaCopies'],1)for i,x in c['fills']],
  'fills':[[i//9,i%9,0]for i in sorted({i for c in e['ideaCopies']for i,x in c['fills']})],'notes':notes,
  'crowdedWarnings':[{'slot':k,'constraints':c['outcome']['state']['crowdedConstraints']}for k,c in enumerate(e['ideaCopies'],1)if not c['outcome']['state']['valid']]}
 data=pack(f'Multi-coloring example {n}',e['grid'],m,expected)
 data['presentation']['chainLines']=lines+again;data['presentation']['chainColours']=colouring+paint;data['presentation']['chainArrows']=arrows
 if warnings:data['presentation']['warningFrames']=warnings
 return data

def practice(e,*,b):
 info=bug_pairing.illustration(e,base=b);cells=info['cells'];m=Motion();warnings=[]
 m.cue('A practice board. It is a DIFFERENT puzzle with two answers.',BOARD,3600)
 m.cue('Every empty cell has just two notes.',group(cells),3200)
 for k,branch in enumerate(e['copies']):
  if k:m.tap(slot(1))
  m.cue('Copy the board.',slot(k+2),1200);m.tap(slot(k+2))
  for s,(i,x) in enumerate(branch):
   if s==0:m.cue(f'{"Try"if k==0 else"Now try the other note,"} {x} in {short(i)}.',cell(i),2200);m.fill(i,x)
   else:
    if s==1:m.cue('The rest follow.',group(cells),1800)
    m.tap(cell(i),2)
  m.cue('Full, with no rule broken. The app flags these four: they could swap.'if k==0 else'Also full. All four swapped. So two answers.',group(cells),3400);m.now+=900;warnings.append(m.now-200)
 m.tap(slot(1))
 expected={'initialStatus':'dilemma','boards':3,'overlays':[],'validSlots':[0],
  'slotFills':[[k,i//9,i%9,x]for k,br in enumerate(e['copies'],1)for i,x in br],'fills':[[i//9,i%9,0]for i in cells],'notes':[],
  'uniquenessWarnings':[{'slot':k,'cells':cells}for k in(1,2)]}
 data=pack('BUG+1 practice board',e['grid'],m,expected);data['presentation']['warningFrames']=warnings;return data

def real(e,n,*,b):
 p=e['pattern'];odd,d=p['cell'],p['digit'];g=list(map(int,e['grid']));cs=b._candidates(g);m=Motion();m.now=500
 others=sorted(cs[odd]-{d})
 m.focus.append({'start':m.now,'duration':5600,'shape':'rect','target':cell(odd),'from':6,'to':2})
 m.cue('The notes light up: every empty cell has two, except the outlined one.',BOARD,5600,mark=False)
 for unit,label in((range(odd//9*9,odd//9*9+9),'row'),(range(odd%9,81,9),'column'),([(odd//27*3+r)*9+odd%9//3*3+c for r in range(3)for c in range(3)],'box')):
  live=[i for i in unit if d in cs.get(i,())];assert len(live)==3
  m.cue(f'{d} fits three places in this {label}. The other digits fit two.',group(live),3200)
 m.cue(f'Without this {d}, the notes would pair up and give two answers.',cell(odd),3800)
 m.cue('Copy the puzzle.',slot(2),1200);m.tap(slot(2))
 m.cue(f'So put {d} in {short(odd)}.',cell(odd),2200);m.fill(odd,d)
 m.cue('No warning. The pairing is broken.',cell(odd),3000)
 m.tap(slot(1));m.overlay(2)
 for i,x in e['targets']:m.cue(f'Cross out {x} in {short(i)}.',cell(i),1500);m.strike(i,x)
 m.cue(f'Only {d} is left there.',cell(odd),2600)
 expected={'initialStatus':'dilemma','boards':2,'overlays':[[1,0]],'validSlots':[0,1],'slotFills':[[1,odd//9,odd%9,d]],
  'fills':[[odd//9,odd%9,0]],'notes':[[odd//9,odd%9,x,x==d]for x in sorted(cs[odd])]}
 return pack(f'BUG+1 example {n}',e['grid'],m,expected,(e['frames'],e['labels']))


def validate_story(data,e,*,base,prior):
 n=int(e['id'].rsplit('-',1)[1])
 if e['slug']=='multi-coloring':expected=multi(e,n,b=base,prior=prior)
 elif e.get('kind')=='different-puzzle-pure-bug-pairing-illustration':expected=practice(e,b=base)
 else:expected=real(e,n-1,b=base)
 canonical=lambda q:json.dumps(q,sort_keys=True,separators=(',',':'))
 if canonical(data)!=canonical(expected):raise ValueError('Animation does not match the proved idea case')
