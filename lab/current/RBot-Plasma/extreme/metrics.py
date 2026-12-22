from pathlib import Path
import json
for f in [Path(x+'/0.log') for x in ('holdE','airE','e')]+[Path('e/1.log')]:
 s=f.read_text()
 ev={}
 for ln in s.splitlines():
  t=ln.split()
  if t:ev.setdefault(t[0],[]).append(t[1:])
 print(f,'trucks lost by 10 min / overall',sum(int(a[0])<=600000 for a in ev.get('TL',[])),len(ev.get('TL',[])), 'bunkers logged',len(ev.get('SITE',[])), 'AA units',sum('AAGun' in a[-1] for a in ev.get('RBUNIT',[])))
 if '__REPORTextended__' in s:
  r=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
  print('time',r['gameTime']//1000,'seconds',[(x['usertype'],x['kills'],x['droidsLost'],x['oilRigs']) for x in r['playerData']])
