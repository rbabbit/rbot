import json,re,collections,struct,io,zipfile,hashlib
from collections import Counter
def num(f):
 v=0
 for a,m in zip([78,95,32,70,0],[1,78,7410,237120,16598400]):
  b=f.read(1)[0]
  if b<256-a:return v+b*m
  v+=(511-a-b)*m
def packets(j):
 f=open('../series/'+str(j)+'.wzrp','rb')
 u=lambda:int.from_bytes(f.read(4),'big')
 f.read(4); g=json.loads(f.read(u()))['gameOptions']
 u();z=f.read(u())
 assert hashlib.sha256(z).hexdigest().startswith('549144')
 t=0
 while True:
  who,k=f.read(2)
  if k==255:break
  d=f.read(int.from_bytes(f.read(2),'big'))
  if k==120:
   p=io.BytesIO(d);num(p);t=num(p)
  else:yield t,k,d
def actions(j):
 for t,k,d in packets(j):
  if k!=112 or d[1]==2:continue
  p,sub,o=d[:3];f=io.BytesIO(d[3:]);x=num(f);y=num(f)
  if sub:x,y=x//256,y//256
  if o not in (2,3,13,14,21,31):continue
  f.read(1);n=num(f);i=0
  for _ in range(n):
   i=(i+num(f))%4294967296
   yield t,p^(j%2),i,o,x,y
  assert not f.read()

from pathlib import Path
if __name__=='__main__':
 for j in range(10):
  # player 1 in logical pairing is always BFC, independently of physical start.
  byTick={}
  for t,p,i,o,x,y in actions(j):
   if p!=1 or o not in (2,31,13,14):continue
   frame=2+500*((t-2)//500)
   byTick.setdefault(frame,{})[i]=[o,x,y,t]
  Path(f'samples/{j}.json').write_text(json.dumps(byTick,separators=(',',':')))
