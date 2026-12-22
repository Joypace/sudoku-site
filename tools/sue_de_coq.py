"""Sue de Coq counting and pair refutations; ordinary copy helper for chain lessons."""
from copy import deepcopy
from itertools import combinations

def derive(p,cs,*,base):
 b=base;b._require(type(p)is dict and set(p)=={'kind','line','box','intersection','lineCell','boxCell','digits','lineDigits','boxDigits','residualDigits'},'Exact basic Sue de Coq fields required');b._require(p['kind']=='sue-de-coq-basic','Basic Sue de Coq required')
 line=p['line'];b._require(type(line)is dict and set(line)=={'kind','index'}and line['kind']in ['row','column'],'One exact row or column required');index=b._integer(line['index'],9,'line index');u=b.UNITS[index+(9 if line['kind']=='column'else 0)];box=b._integer(p['box'],9,'box');v=b.UNITS[18+box]
 cells=b._cells(p['intersection']);b._require(len(cells)in [2,3]and cells==sorted(cells)and set(cells)<=u&v and all(i in cs for i in cells),'Two or three live intersection cells required');digits=b._digits(p['digits'],len(cells)+2);b._require(set().union(*(cs[i]for i in cells))==digits,'Declare the complete intersection candidate union')
 a=b._integer(p['lineCell'],81,'line cell');z=b._integer(p['boxCell'],81,'box cell');ad=b._digits(p['lineDigits'],2);zd=b._digits(p['boxDigits'],2)
 b._require(a in u-v and z in v-u and cs.get(a)==ad and cs.get(z)==zd,'Each side needs one actual two-note cell outside the intersection');b._require(ad<=digits and zd<=digits and not ad&zd,'The two side pairs must be disjoint subsets of the intersection candidates')
 residual=b._digits(p['residualDigits'],len(cells)-2);b._require(residual==digits-ad-zd,'Declare every residual intersection digit')
 targets={(i,d)for i in u-set(cells)-{a}for d in cs.get(i,set())&(ad|residual)}|{(i,d)for i in v-set(cells)-{z}for d in cs.get(i,set())&(zd|residual)};b._require(targets,'Sue de Coq must eliminate a candidate')
 named=sorted([*cells,a,z]);frames=b._cell_frames(named)|{b._frame(line['kind'],index),b._frame('box',box)}
 return targets,frames,b._labels(cs,named)

def enumerate_patterns(cs,*,base):
 b=base
 for box in range(9):
  bu=b.UNITS[18+box]
  for line in range(18):
   lu=b.UNITS[line];overlap=sorted(lu&bu&cs.keys())
   if len(overlap)<2:continue
   left=[i for i in sorted(lu-bu)if len(cs.get(i,()))==2];right=[i for i in sorted(bu-lu)if len(cs.get(i,()))==2]
   for count in [2,3]:
    for intersection in combinations(overlap,count):
     digits=set().union(*(cs[i]for i in intersection))
     if len(digits)!=count+2:continue
     for a in left:
      if not cs[a]<=digits:continue
      for z in right:
       if not cs[z]<=digits or cs[a]&cs[z]:continue
       p={'kind':'sue-de-coq-basic','line':{'kind':'row'if line<9 else'column','index':line%9},'box':box,'intersection':list(intersection),'lineCell':a,'boxCell':z,'digits':sorted(digits),'lineDigits':sorted(cs[a]),'boxDigits':sorted(cs[z]),'residualDigits':sorted(digits-cs[a]-cs[z])}
       try:targets,frames,labels=derive(p,cs,base=b)
       except ValueError:continue
       yield p,targets,frames,labels

def _wheel_ok(i,d):return d!=5 and not(i%9==0 and d in(1,4,7))and not(i%9==8 and d in(3,6,9))

_IDEA = None
def _idea():
 global _IDEA
 if _IDEA is None:
  import importlib.util
  from pathlib import Path
  spec=importlib.util.spec_from_file_location('_sue_de_coq_idea',Path(__file__).with_name('sue_de_coq_idea.py'))
  _IDEA=importlib.util.module_from_spec(spec);spec.loader.exec_module(_IDEA)
 return _IDEA

def _roles():
 from types import SimpleNamespace
 return SimpleNamespace(derive=derive,_wheel_ok=_wheel_ok)

def validate(e,*,base):
 return _idea().validate(e,base=base,sue=_roles())

def validate_story(data,e,*,common,base):
 if e.get('slug')=='sue-de-coq':return _idea().validate_story(data,e,base=base,sue=_roles())
 checks=data.get('expected',{});notes=checks.get('notes');fills=checks.get('fills')
 base._require(type(notes)is list and all(type(q)is list and len(q)==4 and all(type(v)is int for v in q[:3])and type(q[3])is bool for q in notes),'Typed note coordinates and boolean flags required');base._require(type(fills)is list and all(type(q)is list and len(q)==3 and all(type(v)is int for v in q)for q in fills),'Typed original fill coordinates and digits required')
 grid=list(map(int,e['grid']));cs=base._candidates(grid);removed=set(map(tuple,e['targets']));expected_notes=[[i//9,i%9,d,(i,d)not in removed]for i in sorted(cs)for d in sorted(cs[i])];checks=data.get('expected',{})
 base._require(checks.get('notes')==expected_notes,'Assert every original note: only the proved targets may disappear');base._require(checks.get('fills')==[[i//9,i%9,d]for i,d in enumerate(grid)],'Assert every original fill and every unfilled Root cell')
 projected=deepcopy(data);projected['expected']['notes']=[[i//9,i%9,d,False]for i,d in e['targets']];touched=sorted({i for branch in e['branches']for i,d in branch});projected['expected']['fills']=[[i//9,i%9,0]for i in touched];common.validate_story(projected,e)
 times=data.get('presentation',{}).get('trialFrames');base._require(type(times)is list and len(times)==len(e['branches'])and all(type(t)is int for t in times),'One unobscured result view per copied board required');frames=data['frames']
 for k,t in enumerate(times):
  start=next(i for i,f in enumerate(frames)if f['do']=='tap'and f.get('at')=={'part':'slot','slot':k+2});end=next(i for i in range(start+1,len(frames))if frames[i]['do']=='tap'and frames[i].get('at')=={'part':'slot','slot':1});releases=[f['time']for f in frames[start:end]if f['do']in ['up','tap']]
  base._require(max(releases)+500<=t<frames[end]['time'],'Result view must follow all real fills and precede returning to Root');base._require(not any(c['start']<=t<=c['end']+200 for c in data.get('presentation',{}).get('captions',[])),'Result view must be unobscured')
