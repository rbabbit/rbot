import json,glob,collections
from pathlib import Path
d=Path('/home/punkech/checkplasma.a8C2lB')
def report(f):return json.JSONDecoder().raw_decode(Path(f).read_text().split('__REPORTextended__')[-1])[0]
for f in ['test3/0.log',next((d/'home/logs').glob('gamelog*'))]:
 x=report(f);print(x['gameTime'],[(p['kills'],p['droidsLost'],p['structureKills']) for p in x['playerData']])
last={};shots=collections.Counter();moved=set();fired=set();rtr=set();first={};ys={};before=set()
for line in open(d/'evidence'):
 a=line.split()
 if a[2]!='0':continue
 t=int(a[0]);i=a[3];p=a[4:6];w=a[12];s=int(a[10])
 if a[1]=='D':
  if a[15] in ('14','35'):rtr.add(i)
  if i in last and p!=last[i]:moved.add(i)
  if t>=1127002 and int(a[5])>40*128:ys[i]=1
 if t-100<s<=t:
  shots[w]+=1;first.setdefault(w,s)
  if a[1]=='D':
   if i in moved and p==last.get(i):fired.add(i)
   if t<1127002:before.add(i)
 last[i]=p
print(shots,'first',first,'moved then stationary fire',len(fired),'rtr',len(rtr),'crossed',len(ys),'before',len(before))
