import gzip,struct,json,time,re
from replay_limits import VIEW_LIMIT
def encode(stream,dest,deadline=None,check=lambda:True):
 meta=[];ids={};prev={};cur={};k=-1;last=time.monotonic();start=0
 rec=struct.Struct('<7H')
 with gzip.open(dest,'wb',compresslevel=6) as out:
  out.write(b'RB5\0')
  def flush():
   nonlocal cur,prev,last
   if not cur or k>72000:raise ValueError('invalid frame')
   if k%32==0 and dest.stat().st_size>VIEW_LIMIT:raise ValueError('size')
   if time.monotonic()-last>1:
    last=time.monotonic()
    if not check():raise InterruptedError()
   gone=prev.keys()-cur.keys();buf=bytearray()
   for j,r in cur.items():
    if prev.get(j)!=r:
     x,y,h,hp,t,w=r
     buf.extend(rec.pack(j,x,y,h,hp,ids.get(t,-1)+1,w))
   out.write(struct.pack('<HH'+'H'*len(gone),len(gone),len(buf)//14,*gone)+buf)
   prev,cur=cur,{}
  for line in stream:
   if line.startswith(b'T '):
    if k>=0:flush()
    k+=1;t=int(line[2:])
    if not k:start=t
    if t!=start+k*100:raise ValueError('tick')
    continue
   v=line.split();i=int(v[2]);s=v[0]==b'S'
   if i not in ids:
    if len(ids)>=15000 or v[1] not in (b'0',b'1') or not all(re.fullmatch(rb'[a-zA-Z0-9_.-]{1,95}',n) for n in v[11:12 if s else 14]):raise ValueError('metadata')
    ids[i]=len(meta);meta.append([int(v[1]),s,v[11].decode(),int(v[7]),int(v[8]),i,*[n.decode() for n in v[12:14] if not s],[]])
   j=ids[i]
   if not s:
    info=meta[j];changes=info[-1];m=int(v[7])
    if m!=(changes[-1][1] if changes else info[3]):changes.append([k,m])
   shot=int(v[9])
   cur[j]=(int(v[3]),int(v[4]),int(v[5]),int(v[6]),int(v[10]) if shot and shot>t-100 else 0,int(v[-1]) if not s or v[11] in (b'WallTower02',b'PillBox5',b'Sys-SensoTower02',b'A0CommandCentre') else 0)
  flush()
  if deadline and abs(deadline-t/1000)>5:raise ValueError(('duration',deadline,t))
  txt=json.dumps(meta,separators=(',',':')).encode()
  out.write(txt+struct.pack('<I',len(txt)))
 return k+1

