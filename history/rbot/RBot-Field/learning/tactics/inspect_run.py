from train import *
import collections
folder=sys.argv[1]
m=read(Path(folder)/'memory.json')
g=m['games']
print('Updates',len(g),'wins',sum(r['win'] for r in g))
for op in train:
 rs=[r for r in g if r['opp']==op]
 if rs:
  c=collections.Counter(r['context'] for r in rs)
  print(op,dict(c),'wins',sum(r['win'] for r in rs),'/',len(rs),'pick',opts[max(range(81),key=m['w'][c.most_common()[0][0]].__getitem__)],'won',collections.Counter(''.join(map(str,r['actions'])) for r in rs if r['win']))
for folder in sys.argv[2:]:
 rs=[read(f) for f in Path(folder).glob('*.json')]
 print(folder,len(rs),sum(r['win'] for r in rs),collections.Counter(r['opp'] for r in rs if not r['win']))
