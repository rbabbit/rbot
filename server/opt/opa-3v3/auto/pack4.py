import gzip,json,re,os,time
from pathlib import Path
def encode(stream,dest,deadline=None,check=lambda:True):
 idx={};prev={};cur={};defs=[];n=0;t=-1;last=time.monotonic()
 with gzip.open(dest,'wb',compresslevel=3) as out:
  def put(v):
   out.write(json.dumps(v,separators=(',',':')).encode()+b'\n')
  def flush():
   nonlocal prev,cur,n,last
   if not cur:raise ValueError('empty world')
   if time.monotonic()-last>2:
    if not check():raise InterruptedError
    last=time.monotonic()
   if n>14400 or (n%32==0 and dest.stat().st_size>16*1024**2):raise ValueError('limits')
   put([list(prev.keys()-cur.keys()),[x for i,v in cur.items() if prev.get(i)!=v for x in (i,*v)]])
   prev=cur;cur={};n+=1
  for l in stream:
   if l.startswith(b'T '):
    if t!=-1:flush()
    nt=int(l[2:])
    if t!=-1 and nt-t!=500:raise ValueError('time discontinuity')
    t=nt
    continue
   v=l.split()
   p,i,x,y,r,h,m,k,shot,target=map(int,v[1:11])
   if i not in idx:
    if len(idx)>15000 or p not in (0,1) or not re.fullmatch(rb'[a-zA-Z0-9_.-]{1,95}',v[11]):raise ValueError('metadata')
    idx[i]=len(idx);defs.append([p,v[0]==b'S',v[11].decode(),m,k,i])
   cur[idx[i]]=(x,y,r//256,h,target if shot>t-500 and shot else 0)
  flush()
  if deadline and abs(deadline-t/1000)>5:raise ValueError(('duration',deadline,t))
  put(defs)
 return n
if __name__=='__main__':
 import concurrent.futures
 def job(f):
  log=(f.parent/'log').read_bytes().split(b'__REPORTextended__')[-1].decode(errors='replace')
  x=json.JSONDecoder().raw_decode(log)[0]
  out=Path(f.parent.name+'.r4')
  n=encode(f.open('rb'),out,x['gameTime']/1000)
  print(f.parent.name,n,out.stat().st_size,[(p['usertype'],p['kills']) for p in x['playerData']],flush=True)
 with concurrent.futures.ProcessPoolExecutor(4) as e:list(e.map(job,Path('/home/punkech/duel4d/batch').glob('*/world.txt')))
