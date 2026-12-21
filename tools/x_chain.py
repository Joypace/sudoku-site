"""Single-digit alternating chains, complete first unit and named actual singles."""
import re,time

def derive(p,cs,*,base):
 b=base;b._require(type(p)is dict and set(p)=={'kind','digit','nodes','strongUnits','weakUnits'},'Exact X-Chain fields required');b._require(p['kind']=='x-chain','X-Chain required');d=b._integer(p['digit'],10,'chain digit',1);nodes=b._cells(p['nodes']);b._require(len(nodes)in[6,8,10]and all(d in cs.get(i,())for i in nodes),'At least three live strong pairs required; do not relabel a short Turbot Fish');strong=p['strongUnits'];weak=p['weakUnits'];b._require(type(strong)is list and type(weak)is list and len(strong)==len(nodes)//2 and len(weak)==len(strong)-1,'Alternate strong and weak links, beginning and ending strong');frames=b._cell_frames([nodes[0],nodes[-1]])
 for u in strong+weak:b._require(type(u)is dict and set(u)=={'unit','unitIndex'},'Exact named unit fields required')
 for k,u in enumerate(strong):
  unit=b._unit(u);b._require(b._live(cs,unit,d)==set(nodes[2*k:2*k+2]),'Each strong pair must exhaust the actual unit digit');frames.add(b._frame(u['unit'],u['unitIndex']))
 for k,u in enumerate(weak):b._require(set(nodes[2*k+1:2*k+3])<=b._unit(u),'Weak neighbors must see each other')
 targets=b._common(cs,[nodes[0],nodes[-1]],d);b._require(targets and not any(i in nodes for i,v in targets),'Keep every common-peer target, outside the named chain')
 return targets,frames,b._labels(cs,nodes,{d})

def validate(e,*,base):
 b=base;b._require(type(e)is dict and e.get('slug','x-chain')=='x-chain'and type(e.get('grid'))is str and re.fullmatch('[0-9]{81}',e['grid']),'Exact X-Chain starting grid and namespace required');g=list(map(int,e['grid']));cs=b._candidates(g);b._consistent(g,cs);b._require(not b._forced(g,cs),'Root must have zero singles');targets,frames,labels=derive(e['pattern'],cs,base=b);raw=[b._choice(q)for q in e['targets']];b._require(len(raw)==len(set(raw))and set(raw)==targets,'Keep all chain eliminations');b._appearance(e['frames'],frames,4,'Chain frames');b._appearance(e['labels'],labels,3,'Chain labels');b._constraint_choice_branches(e,g,cs,targets);p=e['pattern'];u=p['strongUnits'][0];expected={'kind':'unit-digit','unit':u['unit'],'unitIndex':u['unitIndex'],'digit':p['digit'],'choices':[[i,p['digit']]for i in sorted(p['nodes'][:2])]};b._require(e['branchCoverage']=={'kind':'constraint-choice-set','constraint':expected},'First guesses must exhaust the original first strong unit, with the technique digit');expected_branches={p['nodes'][0]:[[p['nodes'][0],p['digit']]],p['nodes'][1]:[[i,p['digit']]for i in p['nodes'][1::2]]};b._require(e['branches']==[expected_branches[i]for i,d in expected['choices']],'Follow the named chain only; no extra assumptions or unrelated fills');recording_limits(e,base=b)


def recording_limits(e,*,base):
 b=base;choices=[b._choice(branch[0])for branch in e['branches']]+[b._choice(q)for q in e['targets']];b._require(all(d!=5 and not(i%9==0 and d in(1,4,7))and not(i%9==8 and d in(3,6,9))for i,d in choices),'Recording cannot guess/strike5 or use forbidden edge wheels');b._require(e['branchOutcomes']==[{'kind':'valid'}for _ in e['branches']],'Only valid native copies are admitted')

def earlier_deductions(cs,*,base,deadline):
 """The mathematical endpoint rule; no UI filters or first-choice assumptions.

 Logical negative audits may include5 and internal targets, even though the
 valid-copy recording profile deliberately does not demonstrate those cases.
 """
 b=base;seen=set()
 for digit in range(1,10):
  pairs={}
  for n,u in enumerate(b.UNITS):
   cells=tuple(sorted(b._live(cs,u,digit)))
   if len(cells)==2:pairs.setdefault(cells,n)
  oriented=[(a,z,pairs[e])for e in sorted(pairs)for a,z in[e,e[::-1]]]
  unit=lambda n:{'unit':('row','column','box')[n//9],'unitIndex':n%9}
  def walk(nodes,strong,weak):
   if time.monotonic()>deadline:raise TimeoutError('Earlier X-Chain enumeration deadline; no qualification')
   if len(nodes)>=6:
    targets=b._common(cs,[nodes[0],nodes[-1]],digit);key=(digit,tuple(sorted(targets)))
    if targets and key not in seen:
     seen.add(key);yield {'pattern':{'kind':'x-chain','digit':digit,'nodes':nodes,'strongUnits':strong,'weakUnits':weak},'targets':targets}
   if len(nodes)>=10:return
   for a,z,n in oriented:
    if a in nodes or z in nodes or a not in b.PEERS[nodes[-1]]:continue
    bridge=next(n for n,u in enumerate(b.UNITS)if{a,nodes[-1]}<=u);yield from walk(nodes+[a,z],strong+[unit(n)],weak+[unit(bridge)])
  for a,z,n in oriented:yield from walk([a,z],[unit(n)],[])


def validate_story(data,example,*,common,base,valid_copy):
 """Keep the valid-copy contract and describe the exhausted unit correctly."""
 valid_copy.validate_story(data,example,common=common,base=base)
 texts=[cue.get('text','')for cue in data['presentation']['captions']]
 base._require(sum(text=='Copy the original to test one of the two starting places.'for text in texts)==len(example['branches'])and not any('this cell’s choices'in text for text in texts),'X-Chain copies exhaust two starting places, not choices of one cell')
