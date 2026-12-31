"""Complete earlier Death Blossom scan, without gesture restrictions."""
from itertools import product
import time
def death(cs,*,b,quality,proof,deadline):
 groups=[g for g in quality.all_groups(cs,b)if len(g['cells'])<=4]
 describe=lambda q:{'cells':q['cells'],'digits':sorted(q['digits']),'unit':('row','column','box')[q['unit']//9],'unitIndex':q['unit']%9}
 for stem in sorted(cs):
  if not 3<=len(cs[stem])<=4:continue
  notes=sorted(cs[stem]);eligible={d:[q for q in groups if stem not in q['cells']and d in q['digits']and all(j in b.PEERS[stem]for j in q['cells']if d in cs[j])]for d in notes}
  if any(not qs for qs in eligible.values()):continue
  for i in sorted(cs):
   if i==stem:continue
   for z in sorted(cs[i]-cs[stem]):
    options=[[q for q in eligible[d]if z in q['digits']and i not in q['cells']and all(j in b.PEERS[i]for j in q['cells']if z in cs[j])]for d in notes]
    if any(not qs for qs in options):continue
    for petals in product(*options):
     if time.monotonic()>deadline:raise TimeoutError('Earlier Death Blossom deadline')
     if len({tuple(q['cells'])for q in petals})!=len(petals)or all(len(q['cells'])==1 for q in petals):continue
     p={'kind':'death-blossom','stem':stem,'z':z,'petals':[{'link':d,'group':describe(q)}for d,q in zip(notes,petals)]};targets=proof.derive(p,cs,base=b,quality=quality)
     if targets:return {'technique':'death-blossom','pattern':p,'eliminations':[list(q)for q in sorted(targets)]}
 return None
