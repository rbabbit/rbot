import tempfile,sys,json,gzip,types
from pathlib import Path
sys.path.insert(0,'/opt/opa-3v3/auto')
a=types.ModuleType('trial')
exec(Path('rbarchive.py.next').read_text(),a.__dict__)
with tempfile.TemporaryDirectory() as d:
 a.ROOT=Path(d)
 a.PUBLIC=Path(d)/'public'
 a.PUBLIC.mkdir()
 rows=[];index={}
 for i,t in enumerate([599,600,601,1200,840,None],1):
  rows.append((i,2181,i,i+1000,json.dumps(['RBot','rbabbit' if i==4 else 'Other']),0 if i==5 else 1))
  index[str(i)]=dict(id=i,stats=t!=None)
  if t!=None:
   (a.PUBLIC/f'{i}.json.gz').write_bytes(gzip.compress(a.encode(dict(duration=t,players=[dict(kills=3)]*2))))
   assert a.short_replay(a.PUBLIC/f'{i}.zip')==(t<600)
 for _ in range(2):a.publish_listed(index,rows)
 assert set(json.loads((a.PUBLIC/'listed.json').read_bytes()))=={'2','3'}
 assert [g['date'] for g in json.loads((a.PUBLIC/'results.json').read_bytes())]==[3,2]
 assert {p.name for p in (a.ROOT/'listed').iterdir()}=={'2','3'}
 print('599,600,601 seconds, unknown duration, hidden user and undecided checks passed')
