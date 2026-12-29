"""One replay per idle run. No match commands or public connections."""
from contextlib import closing
import fcntl,os,json,sqlite3,subprocess,tempfile,time,zipfile,shutil,signal
from pathlib import Path
import rbarchive as a
from pack6 import encode
GAME=Path('/opt/opa-3v3')
from pathlib import Path
import json,re,gzip
def timeline(folder):
 logs=list((folder/'logs').glob('gamelog*'))
 if len(logs)!=1:raise ValueError('log count')
 scores=[];tech=[]
 for l in logs[0].open():
  if not l.startswith('__REPORT'):continue
  x=json.JSONDecoder().raw_decode(l[l.index('{'):])[0]
  ps=sorted(x['playerData'],key=lambda p:p['index'])
  if [p['index'] for p in ps]!=[0,1]:raise ValueError('players')
  pos={p['position']:p['index'] for p in ps}
  scores.append([int(x['gameTime']),*[int(p['kills']) for p in ps]])
  if 'researchComplete' in x and isinstance(x['researchComplete'],list):
   tech=sorted([[int(e['time']),pos[e['position']],e['name']] for e in x['researchComplete'] if e['position'] in pos and re.fullmatch('[A-Za-z0-9._-]{1,120}',e['name'])])
 if not scores:raise ValueError('scores')
 return dict(scores=scores,events=tech),x

def enrich(path,t):
 data=json.loads(gzip.decompress(path.read_bytes()))
 if abs(data['duration']-t['scores'][-1][0]/1000)>5:raise ValueError('duration mismatch')
 data.update(t)
 a.atomic(path,gzip.compress(a.encode(data),mtime=0))

def quiet(start=False):
 mem=int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])
 if mem<(245000 if start else 100000) or (start and os.getloadavg()[0]>.85):return False
 with closing(sqlite3.connect('file:'+str(a.HOME/'lobby.sqlite3')+'?mode=ro',uri=True,timeout=.25)) as db:
  if db.execute("select 1 from games where closed is null and played is not null").fetchone():return False
 for cmd in Path('/proc').glob('[0-9]*/cmdline'):
  try:
   if cmd.stat().st_uid!=os.getuid():continue
   args=cmd.read_bytes().split(b'\0')
   if any(v.startswith((b'--lobbyjoin=',b'--skirmish=')) for v in args):return False
  except OSError:pass
 return True
def convert(z,dest,check):
 try:
  return capture(z,dest,check,'capture7')
 except ValueError as err:
  if str(err) not in ('V6 size','extra size'):raise
  if not check():raise InterruptedError()
  # Spare the established archive limit on very dense recordings.
  print('Using compact V6 capture for size',flush=True)
  dest.unlink(missing_ok=True)
  return capture(z,dest,check,'capture6')

def capture(z,dest,check,engine):
 with zipfile.ZipFile(z) as f:
  files=f.infolist()
  if len(files)!=1 or files[0].file_size>32*a.M:raise ValueError('archive')
  raw=f.read(files[0])
 elapsed=a.inspect(raw)[1]/1000
 if not 0<elapsed<=7200:raise ValueError('duration')
 with tempfile.TemporaryDirectory(dir='/tmp') as td:
  d=Path(td);(d/'maps').mkdir();(d/'replay/multiplay').mkdir(parents=True)
  name='2c-RO_1v1Full_FIX.wz'
  shutil.copyfile(GAME/name,d/'maps'/name)
  (d/'replay/multiplay/duel.wzrp').write_bytes(raw);del raw
  rd,wr=os.pipe()
  (d/'world.txt').symlink_to('/proc/self/fd/'+str(wr))
  cmd=[str(GAME/'auto'/engine),'--datadir='+str(GAME/'data'),'--configdir='+td,'--loadreplay=multiplay/duel.wzrp','--headless','--autogame','--nosound','--portmapping=false','--gamelog-output=log']
  proc=subprocess.Popen(cmd,pass_fds=(wr,),cwd=td,env=dict(HOME=td,LANG='C.UTF-8',LD_LIBRARY_PATH='/opt/rbot-player47/lib:'+str(GAME/'lib')),stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  os.close(wr)
  try:
   with os.fdopen(rd,'rb',buffering=65536) as stream:
    count=encode(stream,dest,elapsed,check)
   if proc.wait(timeout=90)!=0:raise ValueError('playback')
   return count,timeline(d)
  finally:
   if proc.poll() is None:proc.kill();proc.wait()
def queue_order(row):
 # Time of last attempt, or the match end for a first attempt.
 # Write before starting so even SIGKILL or a service timeout rotates the queue.
 mark=a.ROOT/f"{int(row['id'])}.attempt4"
 try:return mark.stat().st_mtime
 except FileNotFoundError:return row.get('closed') or 0

def main():
 if not a.ROOT.is_mount() or not a.LAB.is_mount():raise RuntimeError('mount')
 tmp=a.ROOT/'render.part';tmp.unlink(missing_ok=True)
 index=json.loads((a.PUBLIC/'index.json').read_bytes())
 ledger=a.verified()
 for row in sorted(index.values(),key=queue_order):
  i=int(row['id']);z=a.PUBLIC/f'{i}.zip';v=z.with_suffix('.r4');fail=a.ROOT/f'{i}.failed4'
  if v.name in ledger or not row["bytes"] or v.exists() or not z.is_file():continue
  if a.short_replay(z):continue
  if fail.exists() and time.time()-fail.stat().st_mtime<86400:continue
  if not quiet(True) or shutil.disk_usage(a.ROOT).free<a.VIEW_LIMIT+6*a.M:return
  attempt=a.ROOT/f'{i}.attempt4'
  attempt.touch()
  print('Converting replay',i,flush=True)
  try:
   n,t=convert(z,tmp,lambda:quiet() and z.exists() and shutil.disk_usage(a.ROOT).free>5*a.M)
   with (a.ROOT/'lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    if z.is_file():
     t,report=t
     a.save(i,report,'replay')
     enrich(a.PUBLIC/f'{i}.json.gz',t)
     closed=z.stat().st_mtime
     os.utime(tmp,(closed,closed));tmp.chmod(0o644);tmp.replace(v)
     attempt.unlink(missing_ok=True)
     fail.unlink(missing_ok=True);(a.ROOT/'refresh').touch()
     print('Published replay',i,n)
  except InterruptedError:print('Deferred',i)
  except Exception as e:fail.touch();print('Deferred',i,type(e).__name__,str(e)[:75])
  finally:tmp.unlink(missing_ok=True)
  return
if __name__=='__main__':main()


