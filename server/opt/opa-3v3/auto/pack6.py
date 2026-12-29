import gzip,struct,os,shutil,tempfile,time
from frames6 import encode as frames
from replay_limits import VIEW_LIMIT

def encode(stream,dest,deadline=None,check=lambda:True):
 # Stream deltas in a second gzip member, keeping the original frame codec.
 limit=VIEW_LIMIT
 with tempfile.TemporaryFile(dir='/tmp') as aux:
  with gzip.GzipFile(fileobj=aux,mode='wb',compresslevel=6,mtime=0) as fx:
   fx.write(b'X6\n')
   def rows():
    for line in stream:
     if line[:1] in (b'T',b'D',b'S'):yield line
     elif line[:1] in (b'd',b's',b'L',b'P',b'I'):fx.write(line)
     else:raise ValueError('unrecognized capture')
   def ok():
    if aux.tell()>32*1024**2:raise ValueError('extra size')
    return check()
   n=frames(rows(),dest,deadline,ok)
  base=dest.stat().st_size
  print('sizes',base,aux.tell(),flush=True)
  if base+aux.tell()+8>limit:raise ValueError('V6 size')
  if not check():raise InterruptedError()
  aux.seek(0)
  with dest.open('ab') as f:
   shutil.copyfileobj(aux,f,65536)
   f.write(struct.pack('<I4s',base,b'RB6\0'))
  return n

