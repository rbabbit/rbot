from pathlib import Path
import zipfile,csv,hashlib
d=Path('revised')
target='RBot-Cannon-5050-CounterRox.js'
assert (Path('../../../../../')/target).read_bytes()==Path('counter.js').read_bytes()
files={target:Path('counter.js'),'Report.md':Path('Report.md'),'black.js':Path('black.js')}
for game in ('camp','rox'):
 rows=list(csv.DictReader((d/game/'evidence.csv').open()))
 assert len(rows)==25 and sum(r['result']=='winner' for r in rows)==(25 if game=='camp' else 24)
 for r in rows:
  p=d/game/(r['index']+'.wzrp')
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['replaySHA256']
 for pat in ('*.wzrp','*.log','*.frames','evidence.csv','*.playback'):
  for p in (d/game).glob(pat):files[str(p.relative_to(d))]=p
with zipfile.ZipFile('CounterRox-50.zip','w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for k,p in files.items():z.write(p,k)
with zipfile.ZipFile('CounterRox-50.zip') as z:assert z.testzip() is None and len([p for p in z.namelist() if p.endswith('.wzrp')])==50
