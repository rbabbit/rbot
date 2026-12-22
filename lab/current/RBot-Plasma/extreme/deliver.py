from pathlib import Path
from score import readmatch
import csv,json,hashlib,zipfile,shutil
root=Path('reserved')
def getstats(folder):
 data=[]
 for p in sorted(folder.glob('*.log')):
  s=p.read_text()
  row=readmatch(p);i=int(p.stem)
  assert 'Fixture seed '+str(914000+i) in s
  checks=[r.split() for r in s.splitlines() if r.startswith('CHECK ')]
  row.update(enemyMaxBays=max(int(x[4]) for x in checks),enemyFirstBaySeconds=checks[-1][-1],enemyReturnOrders=checks[-1][6],enemyHealedAndFired=checks[-1][9])
  assert row['result'] in ['Win','Loss','Unresolved'] and p.with_suffix('.wzrp').stat().st_size>50000
  data.append(row)
 assert len(data)==10
 with (folder/'results.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
 return data
def summary(data):
 return {k:sum(r[k] for r in data) for k in ['lostInFirst10','lostDuringFortress','trucksLost']}|{k:sum(r['result']==k for r in data) for k in ['Win','Loss','Unresolved']}|{'bunkers':[r['bunkers'] for r in data],'fortresses':[r['fortresses'] for r in data],'VTOL launches':sum(r['launch100']!='-' for r in data)}
a=getstats(Path('guard'));b=getstats(root)
text="""RBot Extreme • local Warzone 2100 4.7.0
Both batches use scripted Brandox3 opposition with repair facilities, mobile repair and return-for-repair logic. These are simulated games, not results against the human.
Map RO_1v1Full_FIX. Full bases, T1, high power, no alliances or scavengers, Medium. Same seeds 914000–914009 alternating north and south. File indices are zero-based. All times are game minutes and seconds.
guard is the first construction safety revision. reserved additionally keeps the bunker slot reserved while a delayed truck is building.
Fortress losses count all trucks lost between the first fortress order and conversion. They include other jobs during that period. Counts are cumulative completions, not surviving buildings. Enemy healing includes mobile and automatic repairs.
Unresolved means no engine verdict. Stop conditions are 15 minutes after the first base orders, 141m40s game time or a 900s wall-clock safety timeout.
reserved/5.wzrp is the recommended replay for the corrected build. guard/1.wzrp is the original example shared in Downloads. guard/1.trace records repair and aircraft target observations. The VTOL code explicitly orders attacks on structures but some later shots hit tanks. prior-repair.trace covers early repairs in the previous e/0 replay.
Python test scripts rely on the existing PC's WSL Warzone arena and local paths.
"""
for name,data in [('guard',a),('reserved',b)]:
 text+='\n'+name+' '+hashlib.sha256(Path(name+'.js').read_bytes()).hexdigest()+'\n'+json.dumps(summary(data),indent=2)+'\n'
 print(name,summary(data))
Path('Truck-tests.txt').write_text(text)
shutil.copy2('reserved.js','../RBot-Extreme-Guard.js')
package=Path('../RBot-Extreme-Guard-tests.zip')
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
 for f in ['Truck-tests.txt','guard.js','reserved.js','brand.js','trials.py','score.py','limit.py','proof.sh','proof.awk','prior-repair.trace']:
  z.write(f)
 for folder in [root,Path('guard')]:
  for p in folder.iterdir():
   if p.stat().st_size and p.suffix in ['.log','.trace','.frames','.csv','.wzrp']:z.write(p)
with zipfile.ZipFile(package) as z:assert z.testzip() is None
