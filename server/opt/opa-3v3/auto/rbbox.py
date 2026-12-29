import os,sys,re,json,hashlib,time,subprocess as sp,signal,socket,fcntl,shutil
from pathlib import Path
import tempfile
from replay_limits import archive_limit
from http.server import BaseHTTPRequestHandler
ROOT=Path('/var/lib/rbarchive')
PUBLIC=ROOT/'public'
MAN=ROOT/'verified.json'
HOST=os.environ.get('WZ_REPLAY_STORAGE_HOST','storage.invalid')
OPTIONS=['-F','/dev/null','-i',os.environ['CREDENTIALS_DIRECTORY']+'/key','-oBatchMode=yes','-oIdentitiesOnly=yes','-oStrictHostKeyChecking=yes','-oUserKnownHostsFile=/opt/opa-3v3/auto/box.host','-oConnectTimeout=8','-oServerAliveInterval=5','-oServerAliveCountMax=2','-oPort=23']
def remote(name,h):
 assert re.fullmatch(r'[0-9]{1,12}\.(zip|r4)',name) and re.fullmatch('[a-f0-9]{64}',h)
 stem,ext=name.split('.')
 return 'archive/'+stem+'-'+h+'.'+ext
def ledger():
 return json.loads(MAN.read_bytes()) if MAN.exists() else {}
def idle():
 import render4
 return render4.quiet()
def run(cmd,stdin=None):
 if not idle():raise InterruptedError
 with sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE,start_new_session=True) as p:
  try:
   until=time.monotonic()+260
   while True:
    try:
     out,err=p.communicate(input=stdin,timeout=.55)
     if p.returncode:raise RuntimeError(err[-280:].decode(errors='replace'))
     return out
    except sp.TimeoutExpired:
     stdin=None
     if not idle() or time.monotonic()>until:raise InterruptedError
  finally:
   if p.poll() is None:os.killpg(p.pid,signal.SIGKILL)
def ssh(command):
 return run(['ssh',*OPTIONS,HOST,command])
def sftp(commands):
 return run(['sftp','-q','-l','4096','-b','-',*OPTIONS,HOST],commands.encode())
def digest(path):
 return hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
def sync():
 if not ROOT.is_mount() or not idle():print('Deferred during gameplay or low resources');return
 db=ledger()
 files=[f for ext in ['*.zip','*.r4'] for f in PUBLIC.glob(ext) if re.fullmatch(r'[0-9]{1,12}\.(zip|r4)',f.name) and not f.is_symlink()]
 files.sort(key=lambda f:(int(f.stem),f.suffix))
 pending=[p for p in files if db.get(p.name,{}).get('stamp')!=p.stat().st_mtime_ns or db.get(p.name,{}).get('size')!=p.stat().st_size]
 if not pending:return
 OPTIONS.extend(['-oControlMaster=auto','-oControlPersist=15','-oControlPath=/run/rbbox/link'])
 sftp('-mkdir archive\ncd archive\n')
 import rbarchive
 for p in pending:
  try:
   z=p.with_suffix('.zip')
   if rbarchive.short_replay(z):continue
   if not z.exists() and not z.with_suffix('.json.gz').exists():continue
   st=p.stat();h=digest(p);key=remote(p.name,h);tmp='archive/incoming-'+p.name
   if st.st_size>archive_limit(p.name) or not st.st_size:raise ValueError(p.name)
   sftp('put '+str(p)+' '+tmp+'\n')
   if ssh('sha256sum '+tmp).split()[0].decode()!=h:raise ValueError('remote mismatch')
   ssh('mv '+tmp+' '+key)
   if ssh('sha256sum '+key).split()[0].decode()!=h:raise ValueError('verification failed')
   with (ROOT/'lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    if not p.exists() or p.stat().st_mtime_ns!=st.st_mtime_ns or p.stat().st_size!=st.st_size:continue
    db[p.name]=dict(size=st.st_size,stamp=st.st_mtime_ns,sha=h)
    import rbarchive
    rbarchive.atomic(MAN,rbarchive.encode(db))
   print('Verified',p.name,st.st_size,flush=True)
  except FileNotFoundError:continue
 (ROOT/'refresh').touch()
class Request(BaseHTTPRequestHandler):
 def do_HEAD(self):self.do_GET(True)
 def do_GET(self,head=False):
  m=re.fullmatch(r'/([0-9]{1,12}\.(?:zip|r4))(?:\?.*)?',self.path)
  if not m:return self.send_error(404)
  name=m[1];v=ledger().get(name)
  if not v:return self.send_error(404)
  size=v['size'];h=v['sha'];key=remote(name,h)
  if not 0<size<=archive_limit(name):return self.send_error(503)
  if head:return self.send_metadata(name,size)
  # Verify before serving. Bound RAM even for the longest matches.
  with tempfile.SpooledTemporaryFile(max_size=2*1024**2,dir='/var/tmp') as data:
   try:
    with sp.Popen(['ssh',*OPTIONS,HOST,'cat '+key],stdout=sp.PIPE,stdin=sp.DEVNULL) as p:
     try:
      digest=hashlib.sha256()
      while True:
       block=p.stdout.read(131072)
       if not block:break
       if data.tell()+len(block)>size:raise ValueError('length')
       digest.update(block);data.write(block)
      if data.tell()!=size or p.wait(timeout=5) or digest.hexdigest()!=h:raise ValueError('verification')
     finally:
      if p.poll() is None:p.kill()
   except Exception:return self.send_error(503)
   data.seek(0)
   self.send_metadata(name,size)
   shutil.copyfileobj(data,self.wfile,131072)
 def send_metadata(self,name,size):
  self.send_response(200)
  self.send_header('Content-Type','application/zip' if name.endswith('.zip') else 'application/octet-stream')
  if name.endswith('.zip'):self.send_header('Content-Disposition','attachment; filename="RBot-'+name+'"')
  self.send_header('Cache-Control','no-store')
  self.send_header('X-Content-Type-Options','nosniff')
  self.send_header('Content-Length',str(size));self.end_headers()
if __name__=='__main__':
 if sys.argv[1]=='get':
  with socket.socket(fileno=0) as sock:
   sock.settimeout(30)
   try:Request(sock,sock.getpeername(),None)
   except (BrokenPipeError,ConnectionResetError):pass
 else:
  try:sync()
  except InterruptedError:print('Deferred, will retry on next cycle')

