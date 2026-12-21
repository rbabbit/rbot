"""Freeze the saved policy, score the same 35 fixtures and check applied actions."""
from games import *
from learn import load
from collections import Counter
from statistics import median
import re
m=load()
assert m['games']>=12 and min(m['seeds'])>913024
names={'timing','allocation','retreat','flank','defence'}
assert names=={k.split('.')[0] for k in m['table']}
assert any(m['table'].values())
code=build(m['table'])
dest=root/sys.argv[1]
dest.mkdir()
(dest/'RBot.js').write_text(code)
(dest/'knowledge.json').write_text(json.dumps(m,indent=1))
def score(job):
 opp,i=job
 path=dest/opp
 row=play(path,i,opp,913000+i,code)
 assert code==(path/f'{i}.js').read_text()
 samples=Counter()
 for line in (path/f'{i}.log').read_text().splitlines():
  if not line.startswith('MOVE5 '):continue
  _,time,area,key,act,num,*rest=line.split()
  assert int(act)==m['table'].get(key,0)
  if int(num):samples[(area,int(act))]+=1
 return opp,i,row,samples
jobs=[(o,i) for i in range(25) for o in (['bfc_trainer','mgflame'] if i<10 else ['bfc_trainer'])]
with cf.ThreadPoolExecutor(10) as pool:rows=list(pool.map(score,jobs))
protect()
assert m==load()
saved={}
for opp in ['bfc_trainer','mgflame']:
 sub=[(i,r) for o,i,r,s in rows if o==opp]
 old=root.parent/'recovery'/('reserve25' if opp=='bfc_trainer' else 'reserveMG')
 def baseline(i):
  txt=(old/f'{i}.log').read_text()
  assert f'Fixture seed {913000+i}\n' in txt
  x=json.JSONDecoder().raw_decode(txt.split('__REPORTextended__')[-1])[0]
  assert x['playerData'][i%2]['usertype']=='winner' and not x['game']['timeout']
  return x['gameTime']//1000
 print(opp,Counter(r[0] for i,r in sub),'median seconds protected/candidate',median(baseline(i) for i,r in sub),median(r[1] for i,r in sub))
 saved[opp]=sub
samples=sum([s for o,i,r,s in rows],Counter())
assert {a for a,b in samples}==names
print(samples)
saved['windows']={str(k):v for k,v in samples.items()}
(dest/'results.json').write_text(json.dumps(saved,indent=1))
