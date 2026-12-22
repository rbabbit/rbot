from pathlib import Path
import json,collections,subprocess
p=Path('/home/punkech/duel4d/inspect91')
report=json.JSONDecoder().raw_decode((p/'play.log').read_text().split('__REPORTextended__')[-1])[0]
tech=[r['name'] for r in sorted(report['researchComplete'],key=lambda x:x['time']) if r['position']==1]
seen=set();sites=[];jobs=[[],[],[]]
for l in subprocess.check_output(['awk','/^^T /{t=$2} $2==1 && ($1=="S"||$1=="D")&&!s[$3]++{print int(t/1000),$0}'.replace('^^','^'),p/'deep/world.txt'],text=True).splitlines():
 a=l.split();t=int(a[0]);k=a[12]
 if not t:continue
 if a[1]=='S':
  sites.append([t,k,int(a[4])//128,int(a[5])//128]);continue
 typ=int(a[9])
 if typ==13:continue
 w={1:"SensorTurret1Mk1",10:"CyborgSpade",11:"CyborgRepair",3:"Spade1Mk1"}.get(typ,k)
 jobs[2 if a[14]=='V-Tol' else 1 if typ in (5,10,11) else 0].append([t,a[13],a[14],w])
print(len(tech),len(sites),[len(j) for j in jobs],collections.Counter(v[-1] for j in jobs for v in j))
Path('plan.js').write_text('// Blackzemheri-style opponent derived from match 91. Times are seconds.\n'+''.join('const '+k+'='+json.dumps(v,separators=(',',':'))+';\n' for k,v in dict(tech=tech,sites=sites,jobs=jobs).items()))
