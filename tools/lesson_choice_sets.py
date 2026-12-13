"""A copied-board family must exhaust one actual Sudoku constraint."""
def require(ok,message):
 if not ok:raise ValueError(message)

def integer(value,low,high):
 require(type(value)is int and low<=value<=high,'Choice coordinates and digits must be bounded integers')

def validate(starts,choice_set,candidates):
 require(type(starts)is list and len(starts)>=2 and all(type(q)is list and len(q)==2 for q in starts),'At least two explicit founding alternatives required')
 for i,d in starts:integer(i,0,80);integer(d,1,9)
 require(len({tuple(q)for q in starts})==len(starts),'Founding alternatives must be distinct')
 require(type(choice_set)is dict and choice_set.get('kind')in ['cell','unit-digit'],'One named Sudoku constraint required')
 if choice_set['kind']=='cell':
  require(set(choice_set)=={'kind','cell','choices'},'Exact cell choice-set fields required');i=choice_set['cell'];integer(i,0,80)
  expected=[[i,d]for d in sorted(candidates.get(i,set()))]
 else:
  require(set(choice_set)=={'kind','unit','unitIndex','digit','choices'},'Exact unit-digit choice-set fields required')
  kind,n,d=choice_set['unit'],choice_set['unitIndex'],choice_set['digit'];require(kind in ['row','column','box'],'A row, column or box is required');integer(n,0,8);integer(d,1,9)
  cells=range(n*9,n*9+9)if kind=='row'else range(n,81,9)if kind=='column'else[(n//3*3+r)*9+n%3*3+c for r in range(3)for c in range(3)]
  expected=[[i,d]for i in sorted(cells)if d in candidates.get(i,set())]
 require(len(expected)>=2,'A forced single does not need copied-board alternatives')
 choices=choice_set['choices'];require(type(choices)is list and all(type(q)is list and len(q)==2 for q in choices),'Typed complete choices required')
 for i,d in choices:integer(i,0,80);integer(d,1,9)
 require(choices==expected and starts==expected,'First choices must include every alternative of the ONE named constraint, in order')
 return True
