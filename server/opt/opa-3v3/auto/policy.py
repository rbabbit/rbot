from pathlib import Path
import json,hashlib,math,os
ROOT=Path('/var/lib/rblab')
BASE=Path(__file__).with_name('aggressive.js').read_bytes()
DEFAULT=json.loads(BASE.split(b'=',1)[1].split(b';',1)[0])
def digest(b):return hashlib.sha256(b).hexdigest()
def render(n):
 if not isinstance(n,list) or len(n) not in (5,6):raise ValueError('network shape')
 for i,row in enumerate(n):
  orig=(DEFAULT+[[96,11]])[i]
  if type(row)!=list or len(row)!=len(orig):raise ValueError('bank')
  for j,v in enumerate(row):
   if type(v) not in (float,int) or not math.isfinite(v) or abs(v)>5000:raise ValueError('weight')
   if i==5:
    if type(v)!=int or not ((80<=v<=116) if j==0 else (8<=v<=14)):raise ValueError('siege bounds')
   elif j%30>=17 and v!=orig[j]:raise ValueError('fixed weight')
   elif j%30 in (5,6,12,13,16):
    lo,hi={5:(0,1),6:(2,8),12:(300,1070),13:(55,127),16:(.4,2)}[j%30]
    if not lo<=v<=hi:raise ValueError('range')
 code=b'const net='+json.dumps(n,allow_nan=False).encode()+b';'+BASE.split(b';',1)[1]
 if code.index(b';')>8192:raise ValueError('size')
 return code
def read(name,default):
 f=ROOT/name
 if not f.exists():return default
 if f.stat().st_size>65536:raise ValueError('metadata')
 return json.loads(f.read_bytes())
def save(name,d):
 p=ROOT/name;q=p.with_suffix('.new')
 with q.open('w') as f:json.dump(d,f,allow_nan=False);f.flush();os.fsync(f.fileno())
 q.replace(p)
def selected():
 try:return render(read('champ.json',{}).get('net',DEFAULT))
 except Exception:return BASE
def env(code):return code[10:code.index(b';')].decode()
import fcntl
gate=None
def busy(active):
 global gate
 if active and gate is None:
  (ROOT/'request').touch()
  (ROOT/'idle').unlink(missing_ok=True)
  gate=(ROOT/'gate').open('a')
  fcntl.flock(gate,fcntl.LOCK_EX)
 elif not active and gate is not None:
  gate.close();gate=None
  (ROOT/'request').unlink(missing_ok=True)
  (ROOT/'idle').touch()
def trim(home):
 for folder,limit in [('replay/multiplay',12),('logs',3)]:
  total=0
  for f in sorted((home/folder).glob('*'),key=lambda f:f.stat().st_mtime,reverse=True):
   if f.is_symlink() or not f.is_file() or f.suffix not in ('.txt','.log','.wzrp'):continue
   total+=f.stat().st_size
   if total>limit*1024**2:f.unlink()
