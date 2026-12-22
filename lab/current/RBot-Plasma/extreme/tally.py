from pathlib import Path
import sys,json
for path in sorted(Path(sys.argv[1]).glob('*.log')):
 s=path.read_text();ev={}
 for row in s.splitlines():
  t=row.split()
  if t:ev.setdefault(t[0],[]).append(t[1:])
 if not ev.get("EXT"):continue
 e=ev['EXT'][-1]
 print(path.stem,int(e[0])//60000,*[len(ev.get(k,[])) for k in ['SITE','STATION','CASTLE','TL']],sum(x[-2]=='1' and int(x[-1])>0 for x in ev.get('TL',[])),*e[5:8],len(ev.get('AIR100',[])),json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]['playerData'][int(path.stem)%2]['usertype'] if '__REPORTextended__' in s else 'stopped' if path.with_suffix('.wzrp').exists() else 'running')
