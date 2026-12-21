import csv,json,zipfile,hashlib
from pathlib import Path
rows=list(csv.DictReader(open('results.csv')))
assert len(rows)==1000 and all(r['built']==r['logged'] for r in rows)
code=Path('candidate.js').read_bytes()
assert all(r['hash']==hashlib.sha256(code).hexdigest() for r in rows if r['stage'] in ['matched','duel'])
with zipfile.ZipFile('RBot-1000.wz','w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('multiplay/skirmish/rbot1000.js',code)
 z.writestr('multiplay/skirmish/rbot1000.json',json.dumps({'AI':{'name':'RBot','js':'rbot1000.js','tip':'RBot 1000, Cobra half-tracks and cyborgs for RO 1v1 Full FIX'}}))
with zipfile.ZipFile('RBot-1000.wz') as z:
 assert z.testzip() is None and z.read('multiplay/skirmish/rbot1000.js')==code
with zipfile.ZipFile('RBot-1000-source.zip','w',zipfile.ZIP_DEFLATED) as z:
 for ext in ['py','js','json','csv','md']:
  for f in Path('.').glob('*.'+ext):z.write(f)
with zipfile.ZipFile('RBot-1000-replays.zip','w',zipfile.ZIP_DEFLATED) as z:
 z.write('results.csv')
 for r in rows:
  if r['stage'] in ('duel','matched','baseline'):
   z.write(Path(r['stage'])/(r['id']+'.wzrp'),"{stage}/{id}-{opp}-{side}-{outcome}.wzrp".format(**r))
for f in Path('.').glob('RBot-*.zip'):
 with zipfile.ZipFile(f) as z:assert z.testzip() is None
print('verified',hashlib.sha256(code).hexdigest())
