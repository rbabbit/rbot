from pathlib import Path
import re,json,sys
for dir in sys.argv[1:]:
 for f in sorted(Path(dir).glob('*.log')):
  s=f.read_text()
  def rows(n):return [a.split()[1:] for a in s.splitlines() if a.startswith(n+' ')]
  def before(n):return [a for a in rows(n) if int(a[0])<=600000]
  def maxv(v,i):return max([int(a[i]) for a in v]+[0])
  trucks=sum(a[-1]=='truck' for a in before('RBUNIT'))
  print(f, 't',maxv(rows('XP'),0)//1000,'trucks/dead/fighters',trucks,len(before('TL')),len(before('RBUNIT'))-trucks,'bunk/10m/max/empl',maxv(before('FORT'),1),maxv(rows('FORT'),1),maxv(rows('FORT'),2),'repair5',next((a[0] for a in rows('CENTRES') if a[1]=='5'),'-'),'wave',rows('LAUNCH25')[:1],'rtr',maxv(rows('PLGROUP'),3),'errors',s.count('Uncaught')+s.count('Assert in Warzone'),end=' ')
  if '__REPORTextended__' in s:
   x=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0];a=x['playerData'][int(f.stem)%2];print(a['usertype'],a['kills'],a['droidsLost'])
  else:print()
