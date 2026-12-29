"""Reject any earlier singly/doubly linked two-ALS explanation, sizes1..8."""
from itertools import combinations

def matching(cells,cs):
 assigned={}
 def add(i,seen):
  for d in cs[i]:
   if d in seen:continue
   seen.add(d)
   if d not in assigned or add(assigned[d],seen):assigned[d]=i;return True
  return False
 return all(add(i,set())for i in cells)

def all_groups(cs,base):
 peer_bits={i:sum(1<<j for j in base.PEERS[i])for i in range(81)};out=[];seen=set()
 for n,u in enumerate(base.UNITS):
  cells=sorted(set(cs)&u)
  for size in range(1,min(8,len(cells))+1):
   for qs in combinations(cells,size):
    if qs in seen:continue
    seen.add(qs);digits=set().union(*(cs[i]for i in qs))
    if len(digits)!=size+1 or not matching(qs,cs):continue
    places={d:sum(1<<i for i in qs if d in cs[i])for d in digits};common={}
    for d in digits:
     mask=(1<<81)-1
     for i in qs:
      if d in cs[i]:mask&=peer_bits[i]
     common[d]=mask
    out.append({'cells':list(qs),'cellMask':sum(1<<i for i in qs),'digits':digits,'unit':n,'places':places,'common':common})
 return out

def earlier_als_xz(cs,targets,*,base):
 wanted={}
 for i,d in targets:
  if d in cs.get(i,()):wanted[d]=wanted.get(d,0)|(1<<i)
 describe=lambda g:{'cells':g['cells'],'digits':sorted(g['digits']),'unit':g['unit']}
 for a,c in combinations(all_groups(cs,base),2):
  restricted=sorted(d for d in a['digits']&c['digits']if not(c['places'][d]&~a['common'][d]))
  if not restricted:continue
  for z in a['digits']&c['digits']&set(wanted):
   if not(set(restricted)-{z}):continue
   hit=wanted[z]&a['common'][z]&c['common'][z]&~(a['cellMask']|c['cellMask'])
   if hit:
    t=(hit&-hit).bit_length()-1
    return {'technique':'als-xz','rule':'common-digit','target':[t,z],'x':next(d for d in restricted if d!=z),'A':describe(a),'B':describe(c)}
  if len(restricted)<2:continue
  for label,g in [('A',a),('B',c)]:
   for d in g['digits']-set(restricted):
    hit=wanted.get(d,0)&g['common'][d]&~g['cellMask']
    if hit:
     t=(hit&-hit).bit_length()-1
     return {'technique':'als-xz','rule':'double-locked-group','target':[t,d],'restrictedCommon':restricted[:2],'lockedGroup':label,'x':restricted[0],'A':describe(a),'B':describe(c)}
 return None
