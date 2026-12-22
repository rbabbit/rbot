from pathlib import Path
from collections import Counter
import sys
for d in sys.argv[1:]:
 for f in sorted(Path(d).glob('*.log')):
  e={}
  for row in f.read_text().splitlines():
   w=row.split()
   if w:e.setdefault(w[0],[]).append(w[1:])
  print(f,*[(k,e[k][0]) for k in ['AIR100','STAGED','BOMB','DROP','CLEANUP'] if k in e])
  if not f.with_suffix('.trace').exists():continue
  rows=[x.split() for x in f.with_suffix('.trace').read_text().splitlines()]
  pat=[x for x in rows if x[0]=='PATROL']
  shots=[x for x in rows if x[0]=='SHOT']
  if pat:print('patrol starts',len(pat), min(int(x[3]) for x in pat),max(int(x[3]) for x in pat),min(int(x[4]) for x in pat),max(int(x[4]) for x in pat))
  if shots:
   print('first',shots[0], 'early',Counter(x[5] for x in shots if int(x[1])<int(shots[0][1])+15000),'all',Counter(x[5] for x in shots))
