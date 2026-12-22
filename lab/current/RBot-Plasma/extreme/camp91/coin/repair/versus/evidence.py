from pathlib import Path
import csv,re,statistics,zipfile,hashlib,json,collections
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=Path('../advance.js')
assert sha(base)==sha(Path('rox.js'))==sha(Path('camp.js'))
assert sha(Path('counter.js'))==sha(Path('revised/rox.js'))==sha(Path('revised/camp.js'))
assert sha(Path('black.js'))==sha(Path('revised/black.js'))
for d in [Path('rox'),Path('camp'),Path('revised/rox'),Path('revised/camp')]:
 if not (d/'scores.csv').exists(): continue
 rows=list(csv.DictReader((d/'scores.csv').open()))
 n=len(rows)
 for r in rows:
  p=d/r['index']
  s=p.with_suffix('.log').read_text()
  assert p.with_suffix('.wzrp').stat().st_size>10000
  a=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
  assert a['game']['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
  me=a['playerData'][int(r['index'])%2]
  assert me['position']==int(r['index'])%2
  r['produced']=me['droidsBuilt']
  r['refired']=len(set(re.findall(r'^REFIRE [0-9]+ ([0-9]+)',s,re.M)))
  r['replaySHA256']=sha(p.with_suffix('.wzrp'))
 t=[int(r['time'].split(':')[0])*60+int(r['time'].split(':')[1]) for r in rows]
 print(d,n,'wins',sum(r['result']=='winner' for r in rows),'time',min(t),statistics.median(t),max(t),'5 centres, fixed, refired, warning, BFC errors',*[sum(test(r) for r in rows) for test in [lambda r:r['centres']=='5',lambda r:int(r['fixedUnits'])>0,lambda r:r['refired']>0,lambda r:r['reticule']=='True',lambda r:int(r['bfcResearchErrors'])>0]])
 with (d/'evidence.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
