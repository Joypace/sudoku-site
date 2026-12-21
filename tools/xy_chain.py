"""Bivalue chains of differing pairs; neither a three-cell XY-Wing nor Remote Pairs."""
import re,time
def derive(p,cs,*,base):
 b=base;b._require(type(p)is dict and set(p)=={'kind','digit','cells','values','links'},'Exact XY-Chain fields required');b._require(p['kind']=='xy-chain','XY-Chain required');cells=b._cells(p['cells']);values=p['values'];d=b._integer(p['digit'],10,'focus digit',1);b._require(4<=len(cells)<=8 and type(values)is list and len(values)==len(cells)+1,'Four-to-eight distinct chain cells required')
 for x in values:b._integer(x,10,'chain value',1)
 b._require(values[0]==values[-1]==d and all(values[k]!=values[k+1]and cs.get(i)=={values[k],values[k+1]}for k,i in enumerate(cells)),'Every chain cell must have its actual two linked notes');b._require(len({tuple(sorted(cs[i]))for i in cells})>1,'Identical pairs belong to Remote Pairs, not this lesson')
 links=p['links'];b._require(type(links)is list and len(links)==len(cells)-1,'Every between-cell weak link required')
 for k,u in enumerate(links):b._require(type(u)is dict and set(u)=={'unit','unitIndex'}and set(cells[k:k+2])<=b._unit(u),'Adjacent cells must share the named unit')
 targets=b._common(cs,[cells[0],cells[-1]],d);b._require(targets and not any(i in cells for i,v in targets),'Keep every common-peer target outside the named chain');return targets,b._cell_frames(cells),b._labels(cs,cells)
def validate(e,*,base):
 b=base;b._require(type(e)is dict and e.get('slug')=='xy-chain'and type(e.get('grid'))is str and re.fullmatch('[0-9]{81}',e['grid']),'Exact XY-Chain namespace and starting grid required');g=list(map(int,e['grid']));cs=b._candidates(g);b._consistent(g,cs);b._require(not b._forced(g,cs),'Start at zero singles');targets,frames,labels=derive(e['pattern'],cs,base=b);raw=[b._choice(q)for q in e['targets']];b._require(len(raw)==len(set(raw))and set(raw)==targets,'Keep all XY-Chain targets');b._appearance(e['frames'],frames,4,'XY frames');b._appearance(e['labels'],labels,3,'XY labels');b._constraint_choice_branches(e,g,cs,targets);p=e['pattern'];cell=p['cells'][0];choices=[[cell,d]for d in sorted(cs[cell])];b._require(e['branchCoverage']=={'kind':'constraint-choice-set','constraint':{'kind':'cell','cell':cell,'choices':choices}},'Exhaust the actual first cell choices');expected={p['values'][0]:[[cell,p['values'][0]]],p['values'][1]:[[i,p['values'][k+1]]for k,i in enumerate(p['cells'])]};b._require(e['branches']==[expected[d]for i,d in choices],'Only the named actual-single path may follow the first guess');recording_limits(e,base=b)


def recording_limits(e,*,base):
 choices=[base._choice(branch[0])for branch in e['branches']]+[base._choice(q)for q in e['targets']]
 base._require(all(d!=5 and not(i%9==0 and d in(1,4,7))and not(i%9==8 and d in(3,6,9))for i,d in choices),'Recording cannot guess/strike5 or use forbidden edge wheels')
 base._require(e['branchOutcomes']==[{'kind':'valid'}for _ in e['branches']],'Only valid native copies are admitted')

def validate_story(data,example,*,common,base,valid_copy):
 valid_copy.validate_story(data,example,common=common,base=base)

def earlier_deductions(cs,*,base,deadline):
 """All bounded bivalue-chain inferences, including digit5 and internal targets."""
 b=base;two={i for i in cs if len(cs[i])==2};seen=set()
 for start in sorted(two):
  for focus in sorted(cs[start]):
   other=next(iter(cs[start]-{focus}))
   def walk(cells,values,links):
    if time.monotonic()>deadline:raise TimeoutError('Earlier XY-Chain enumeration deadline; no qualification')
    if len(cells)>1 and values[-1]==focus:
     targets=b._common(cs,[cells[0],cells[-1]],focus);key=(focus,tuple(sorted(targets)))
     if len(cells)>=4 and targets and len({tuple(sorted(cs[i]))for i in cells})>1 and key not in seen:
      seen.add(key);yield {'pattern':{'kind':'xy-chain','digit':focus,'cells':cells,'values':values,'links':links},'targets':targets}
     return
    if len(cells)>=8:return
    for j in sorted((two&b.PEERS[cells[-1]])-set(cells)):
     if values[-1]not in cs[j]:continue
     value=next(iter(cs[j]-{values[-1]}));n=next(n for n,u in enumerate(b.UNITS)if{cells[-1],j}<=u);link={'unit':('row','column','box')[n//9],'unitIndex':n%9};yield from walk(cells+[j],values+[value],links+[link])
   yield from walk([start],[focus,other],[])
