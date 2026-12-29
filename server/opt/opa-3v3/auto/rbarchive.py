"""Archive closed, locally hosted RBot 1v1 matches only."""
from pathlib import Path
import zlib, datetime, gzip, json, os, shutil, sqlite3, time, zipfile, re, fcntl, hashlib
ROOT=Path('/var/lib/rbarchive')
PUBLIC=ROOT/'public'
LAB=Path('/var/lib/rblab')
HOME=Path('/var/lib/opa-3v3')
M=1024**2
from functools import lru_cache
from replay_limits import VIEW_LIMIT, MIN_SECONDS, qualifies, qualifies_ms, short_ms
FIELDS='kills droidsBuilt droidsLost structureKills structuresBuilt structuresLost recentPowerWon recentPowerLost researchComplete recentResearchPerformance recentResearchPotential'.split()
def atomic(path,data):
 tmp=path.with_suffix(path.suffix+'.writing')
 with tmp.open('wb') as f:
  f.write(data);f.flush();os.fsync(f.fileno())
 tmp.chmod(0o644)
 tmp.replace(path)
def encode(x):
 return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
def save(i,report,source):
 if not qualifies_ms(report.get('gameTime')):return
 if not ROOT.is_mount():raise OSError('Missing archive mount')
 target=PUBLIC/f'{i}.json.gz'
 if target.exists():return
 ps=sorted(report['playerData'],key=lambda p:p['index'])
 if [p['index'] for p in ps]!=[0,1] or report['game']['mapName']!='RO_1v1Full_FIX':raise ValueError('unexpected game')
 pos={p['position']:p['index'] for p in ps}
 events=[[int(e['time'])//1000,pos[e['position']],e['name']] for e in report.get('researchComplete',[]) if e['position'] in pos and re.fullmatch('[A-Za-z0-9._-]{1,120}',e['name'])]
 d=dict(duration=int(report['gameTime'])//1000,source=source,players=[{k:int(p[k]) for k in FIELDS if k in p} for p in ps],tech=sorted(events))
 atomic(target,gzip.compress(encode(d),mtime=0))
def capture(db,lobby,report):
 try:
  i=db.execute("select id from games where lobby=? and map='rbot'",(lobby,)).fetchone()[0]
  save(i,report,'host')
 except Exception as e:print('RBot archive report failed',type(e).__name__)
def verified():
 f=ROOT/'verified.json'
 return json.loads(f.read_bytes()) if f.exists() else {}
def matches(p,db):
 v=db.get(p.name)
 if not v or not p.is_file() or p.is_symlink() or v['size']!=p.stat().st_size:return False
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()==v['sha']
def evict(p,db):
 view=p.with_suffix('.r4')
 if not matches(p,db):return False
 if view.name not in db and (view.exists() or not short_replay(p)):return False
 if view.exists():
  if not matches(view,db):return False
  view.unlink()
 p.unlink()
 return True
def cleanup(now,need=0):
 # Caller holds the archive lock. Retain space for the next conversion.
 files=sorted(PUBLIC.glob('*.zip'),key=lambda p:p.stat().st_mtime)
 db=verified()
 for p in files:
  if shutil.disk_usage(ROOT).free>=VIEW_LIMIT+10*M+need:break
  evict(p,db)
 for p in ROOT.glob('*.failed4'):
  if not (PUBLIC/(p.stem+'.zip')).is_file():p.unlink()
def inspect(raw):
 if raw[:4]!=b'WZrp':raise ValueError('missing header')
 h=int.from_bytes(raw[4:8],'big');n=int.from_bytes(raw[-4:],'big')
 if not 0<n<65536 or not 0<h<len(raw)-n-16 or raw[-n-8:-n-4]!=raw[-4:]:raise ValueError('missing footer')
 opts=json.loads(raw[8:8+h])['gameOptions']
 if opts['game']['map']!='RO_1v1Full_FIX':raise ValueError('wrong map')
 return opts['netplay.players'][1]['name'],json.loads(raw[-4-n:-4])['gameTimeElapsed']
def archive(path,row,now,recover,discard_only=False):
 i,port,start,closed,names,mask=row
 dest=PUBLIC/f'{i}.zip'
 if path.stat().st_size>32*M:raise ValueError('oversized')
 raw=path.read_bytes()
 opponent,elapsed=inspect(raw)
 if opponent!=json.loads(names)[1]:raise ValueError('opponent mismatch')
 stats=PUBLIC/f'{i}.json.gz'
 if type(elapsed) is not int or elapsed<0:raise ValueError('invalid replay clock')
 if short_ms(elapsed):
  # Profile rotation alone leaves short replays on disk indefinitely.
  if stats.exists() and not short_replay(dest):raise ValueError('duration conflict')
  if not closed or path.is_symlink() or not path.is_file() or path.read_bytes()!=raw:return
  path.unlink()
  stats.unlink(missing_ok=True)
  return
 if discard_only:return
 if stats.is_file() and not stats.is_symlink():
  with gzip.open(stats,'rb') as f:seconds=json.loads(f.read(4194304))['duration']
  if type(seconds) is not int or abs(seconds-elapsed/1000)>5:raise ValueError('replay duration mismatch')
 if recover and not stats.exists():
  src=recover/(path.stem+'.json')
  if src.exists():
   x=json.loads(src.read_bytes())
   p=sorted(x['playerData'],key=lambda p:p['index'])
   if p[1]['name']==opponent and abs(x['gameTime']-elapsed)<3000:
    winner=sum(1<<q['index'] for q in p if q.get('usertype')=='winner')
    if mask and winner!=mask:print('Playback result differs',i,winner,mask)
    else:save(i,x,'replay')
 if not dest.exists():
  cleanup(now,len(raw)+65536)
  if shutil.disk_usage(ROOT).free<len(raw)+12*M+65536:raise OSError('archive full')
  tmp=ROOT/'replay.tmp'
  with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:z.writestr(path.name,raw)
  os.utime(tmp,(closed,closed));tmp.chmod(0o644)
  with zipfile.ZipFile(tmp) as z:
   if z.read(path.name)!=raw:raise ValueError('ZIP mismatch')
  tmp.replace(dest)
 if stats.exists():
  with zipfile.ZipFile(dest) as z:
   if z.read(path.name)==raw:path.unlink()

@lru_cache(maxsize=2048)
def _rated(path,stamp,size):
 with gzip.open(path,'rb') as f:
  return qualifies(json.loads(f.read(4194304))['duration'])

def rated(i):
 # Private results and totals use the same clock as the public list. Never use
 # time spent in the room, which includes loading, pauses and disconnections.
 path=PUBLIC/f'{i}.json.gz'
 try:
  info=path.stat()
  return _rated(path,info.st_mtime_ns,info.st_size)
 except (OSError,zlib.error,ValueError,TypeError,KeyError,EOFError):return False

def short_replay(z):
 # Prefer the game clock used for the public match list.
 report=z.with_suffix('.json.gz')
 try:
  with gzip.open(report,'rb') as f:seconds=json.loads(f.read(4194304))['duration']
  if type(seconds) is int:return 0<=seconds<MIN_SECONDS
 except (OSError,ValueError,TypeError,KeyError,EOFError,zlib.error):pass
 try:
  with zipfile.ZipFile(z) as f:
   files=f.infolist()
   if len(files)!=1 or files[0].file_size>32*M:return False
   return short_ms(inspect(f.read(files[0]))[1])
 except Exception:return False # retain the converter's normal error handling

def publish_listed(index, rows):
 from public_matches import listed
 allowed={i for i,port,start,closed,names,mask in rows if listed(json.loads(names),mask,'Finished')}
 visible={k:v for k,v in index.items() if v['id'] in allowed}
 target=PUBLIC/'listed.json'
 try: previous=json.loads(target.read_bytes())
 except (OSError,ValueError): previous={}
 for key,item in visible.items():
  if not item.get('stats'):continue
  try:
   report=PUBLIC/f"{item['id']}.json.gz"
   info=report.stat()
   rev=f"{item['id']}-{info.st_mtime_ns}-{info.st_size}"
   old=previous.get(key,{})
   if old.get('rev')==rev:
    duration,kills=old['duration'],old['kills']
   else:
    with gzip.open(report,'rb') as stream:data=json.loads(stream.read(4194304))
    duration=data['duration']
    kills=[p['kills'] for p in data['players'][:2]]
   if len(kills)==2 and all(type(n)==int and n>=0 for n in [duration,*kills]):
    visible[key]=dict(item,duration=duration,kills=kills,rev=rev)
  except (zlib.error,OSError,EOFError,ValueError,KeyError,IndexError,TypeError,AttributeError):continue

 visible={k:v for k,v in visible.items() if qualifies(v.get('duration'))}
 allowed={v['id'] for v in visible.values()}
 results=[dict(date=start,opponent=json.loads(names)[1],outcome='win' if mask==1 else 'loss')
          for i,port,start,closed,names,mask in sorted(rows,key=lambda row:(row[2],row[0]),reverse=True)
          if i in allowed]
 markers=ROOT/'listed'
 markers.mkdir(mode=0o755,exist_ok=True)
 markers.chmod(0o755)
 for path in markers.iterdir():
  if path.name.isdigit() and int(path.name) not in allowed:path.unlink()
 for i in allowed:
  path=markers/str(i)
  if not path.exists():atomic(path,b'')
 content=encode(visible)
 if not target.exists() or target.read_bytes()!=content:atomic(target,content)

 feed=PUBLIC/'results.json'
 data=encode(results)
 if not feed.exists() or feed.read_bytes()!=data:atomic(feed,data)

def replay_folders(port):
 # Match host.version_profile and bot_versions.ID, plus pre-version profiles.
 for root in (LAB/str(port),HOME/str(port)/'rbot'):
  if root.is_symlink() or not root.is_dir():continue
  versions=root/'versions'
  bases=[root]
  if versions.is_dir() and not versions.is_symlink():
   bases.extend(p for p in versions.iterdir() if re.fullmatch(r'[0-9a-f]{32}',p.name)
                and not p.is_symlink() and p.is_dir())
  for base in bases:
   folder=base/'replay'/'multiplay'
   if not folder.parent.is_symlink() and not folder.is_symlink() and folder.is_dir():
    yield folder

def maintain(recover=None):
 if not ROOT.is_mount():raise OSError('No dedicated volume')
 now=time.time()
 with (ROOT/'lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  cleanup(now)
  db=sqlite3.connect('file:'+str(HOME/'lobby.sqlite3')+'?mode=ro',uri=True)
  candidates=db.execute("select id,port,played,closed,names,winners,result from games join rosters on id=game where map='rbot' and played is not null").fetchall()
  db.close()
  rows=[r[:6] for r in candidates if r[3] and r[6]=='Finished']
  for port in [2181,2182]:
   for folder in replay_folders(port):
    for path in folder.glob('*_multiplay_p*.wzrp'):
     if path.is_symlink() or not path.is_file() or not path.stat().st_size:continue
     try:
      ts=datetime.datetime.strptime(path.name[:15],'%Y%m%d_%H%M%S').replace(tzinfo=datetime.timezone.utc).timestamp()
      matches=[r for r in candidates if r[1]==port and -3<=r[2]-ts<=120]
      if not matches:continue
      row=min(matches,key=lambda r:abs(r[2]-ts))
      # Prefer the nearest start, including live rooms. Never match an active
      # file to a previous closed lobby, or publish an exited/discarded game.
      if not row[3] or row[3]<ts:continue
      archive(path,row[:6],now,recover,discard_only=row[6]!='Finished')
     except Exception as e:print('Archive skipped',path.name,type(e).__name__,str(e)[:55])
  index={};db4=verified()
  cleanup(now)
  for i,port,start,closed,names,mask in rows:
   z=PUBLIC/f'{i}.zip';s=PUBLIC/f'{i}.json.gz'
   v=z.with_suffix('.r4')
   # Also exclude legacy short games from the internal renderer queue.
   if short_replay(z):
    if not z.exists() and not v.exists() and z.name not in db4 and v.name not in db4 and not s.is_symlink():
     s.unlink(missing_ok=True)
    continue
   nz=z.stat().st_size if z.exists() else db4.get(z.name,{}).get('size',0)
   nv=v.stat().st_size if v.exists() else db4.get(v.name,{}).get('size',0)
   if not (s.exists() or nz):continue
   index[str(start)]=dict(id=i,stats=s.exists(),view=nv if nz else 0,bytes=nz,closed=closed)
  publish_listed(index,rows)
  content=encode(index);target=PUBLIC/'index.json'
  if not target.exists() or target.read_bytes()!=content:atomic(target,content)
  if not (PUBLIC/'tech.json').exists():
   with zipfile.ZipFile('/opt/opa-3v3/data/mp.wz') as z:tech=json.loads(z.read('stats/research.json'))
   atomic(PUBLIC/'tech.json',encode({k:v.get('name',k) for k,v in tech.items()}))
if __name__=='__main__':
 import sys
 maintain(Path(sys.argv[1]) if len(sys.argv)>1 else None)
