import zipfile,hashlib
from pathlib import Path
from collections import Counter
notes=['RBot VTOL Sweep • Warzone 2100 4.7.0','Local skirmishes against the scripted Brandox3 profile, RO_1v1Full_FIX, T1 full base high power.','Two final matches. Times are simulated game times. BOMB is a patrol order, not proof of impact. SHOT entries in the native playback traces record weapon fire and target IDs at sampled ticks.','The engine may acquire tanks inside a patrol corridor. Only later does RBot explicitly order pursuit of tanks.', 'SHA256 '+hashlib.sha256(Path('sweep.js').read_bytes()).hexdigest()]
for i in [4,5]:
 f=Path('sweep',str(i)+'.trace')
 rows=[r.split() for r in f.read_text().splitlines()]
 p=[r for r in rows if r[0]=='PATROL']
 q=[r for r in rows if r[0]=='SHOT']
 assert len(p)==100 and rows[-1][0]=='BUILT'
 first=next((k for k,r in enumerate(q) if r[4]=='D'),len(q))
 notes.append(f'Seed {914000+i}, {len(p)} distinct patrol starts, {first} initial shots before first unit target. First 15 seconds '+str(dict(Counter(r[5] for r in q if int(r[1])<int(q[0][1])+15000))))
Path('sweep/README.txt').write_text('\n'.join(notes)+'\n')
print(*notes[-2:],sep='\n')
with zipfile.ZipFile('../VTOL-Sweep-tests.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['sweep.js','brand.js','trials.py','score.py','raid.awk','raid.sh','report_air.py']:z.write(f)
 for f in Path('sweep').glob('*'):
  if f.suffix in ['.log','.trace','.frames','.wzrp','.txt','.csv']:z.write(f)
with zipfile.ZipFile('../VTOL-Sweep-tests.zip') as z:assert z.testzip() is None
