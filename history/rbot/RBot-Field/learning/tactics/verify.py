from train import *
import csv,collections,zipfile
m=read(Path('first/memory.json'))
assert Path('frozen.js').read_bytes()==Path('../../respond.js').read_bytes()
assert m['n']==len(m['games'])==len(set(r['id'] for r in m['games']))==100
assert estimate(m['games'])['w']==m['w'] and render(m)==Path('check1.js').read_text()
assert render(estimate([]))==Path('reset1.js').read_text()
rows=[]
def check(folder,r):
 i=r['id']
 path=Path(folder)/f'{i}.log'
 s=path.read_text()
 rec=result(path,r['opp'],r['seed'],folder!='orig1')
 assert all(rec[k]==r[k] for k in rec)
 if folder!='orig1':
  assert tuple(r['actions'])==opts[r['policy']]
  assert r['retreats']==int(re.findall('^FIELD (.+)',s,re.M)[-1].split()[5])
  if folder=='check1':
   assert r['n']==100 and r['explore']==-1
   a=m['w'][r['context']]
   assert r['policy']==a.index(max(a))
  elif folder=='reset1':assert r['policy']==0
 units=re.findall('^RBUNIT (\\d+) (\\w+) (\\w+)',s.split('__REPORTextended__')[0],re.M)
 assert len(units)==json.JSONDecoder().raw_decode(re.findall('__REPORTextended__(.+)',s)[-1])[0]['playerData'][i%2]['droidsBuilt']
 assert all(z in ('HalfTrack','CyborgLegs') for t,b,z in units)
 rows.append(dict(folder=folder,**r))
for r in m['games']:
 assert r['seed']==401000+r['id'] and r['opp']==train[r['id']%10//2]
 check('first',r)
for folder in ['check1','reset1','orig1']:
 rs=[read(p) for p in sorted(Path(folder).glob('*.json'))]
 print(folder,len(rs),collections.Counter(r['outcome'] for r in rs))
 for r in rs:
  assert r['seed']==501000+r['id'] and r['opp']==(train+holdout)[r['id']%14//2]
  check(folder,r)
 for op in train+holdout:
  print(op,sum(r['win'] for r in rs if r['opp']==op),end=' ')
 print()
if len(rows)==184:
 with open('matches.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
  w.writeheader();w.writerows(rows)
 print('Verified',len(rows))
