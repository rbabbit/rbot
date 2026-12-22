import sys,sqlite3,os,fcntl,subprocess as sp,json,re,zipfile,gzip,datetime,hashlib
from pathlib import Path
sys.path.insert(0,'/opt/opa-3v3/auto')
import rbarchive as a
root=a.ROOT;pub=a.PUBLIC
assert root.is_mount() and pub.resolve()==Path('/var/lib/rbarchive/public')
db=sqlite3.connect('file:/var/lib/opa-3v3/lobby.sqlite3?mode=ro',uri=True)
host='u651578-sub1@u651578-sub1.your-storagebox.de'
opts=['-oBatchMode=yes','-oStrictHostKeyChecking=yes','-oConnectTimeout=8','-i','/root/.ssh/rbot_storage']
def inventory():
 return set(sp.check_output(['ssh',*opts,'-p','23',host,'ls -1 archive'],timeout=18,text=True).splitlines())
def files(i):
 return [pub/(str(i)+ext) for ext in ['.zip','.r4','.json.gz']]+[root/(str(i)+ext) for ext in ['.attempt4','.failed4']]
targets=set()
for p in pub.glob('*.json.gz'):
 if not p.name.split('.')[0].isdigit() or p.is_symlink():continue
 i=int(p.name.split('.')[0])
 t=json.load(gzip.open(p))['duration']
 if not (type(t)==int and 0<=t<600):continue
 assert db.execute("select 1 from games where map='rbot' and closed is not null and result='Finished' and id=?",(i,)).fetchone()
 z=pub/f'{i}.zip'
 assert z.is_file() and not z.is_symlink()
 with zipfile.ZipFile(z) as f:
  n=f.infolist();assert len(n)==1 and n[0].file_size<32*a.M
  raw=f.read(n[0]);clock=a.inspect(raw)[1]
  assert 0<=clock<600000 and clock//1000==t
 assert all(not f.is_symlink() for f in files(i))
 targets.add(i)
assert targets=={23,29,40,42,48,59,98,99,101,103},targets
assert not any(v['id'] in targets for v in json.load(open(pub/'listed.json')).values())
before=inventory()
def match(name):
 m=re.fullmatch(r'([0-9]+)-[0-9a-f]{64}\.(zip|r4)',name)
 return bool(m and int(m[1]) in targets)
remote=sorted(f for f in before if match(f))
ledger=a.verified()
for name,v in ledger.items():
 if int(name.split('.')[0]) in targets:
  stem,ext=name.split('.')
  assert stem+'-'+v['sha']+'.'+ext in remote
for name in remote:
 if name.endswith('.zip'):
  assert hashlib.file_digest((pub/(name.split('-')[0]+'.zip')).open('rb'),'sha256').hexdigest()==name.split('-')[1][:-4]
old=Path('/root/replay6-stage/old')
oldfiles=[old/f'{i}.json.gz' for i in targets if (old/f'{i}.json.gz').is_file()]
for p in oldfiles:assert not p.is_symlink() and json.load(gzip.open(p))['duration']<600
stats=old.parent/'allStats.json'
allstats=json.load(stats.open())
empty=[]
for base in [a.LAB/'2181',a.LAB/'2182',a.HOME/'2181/rbot',a.HOME/'2182/rbot']:
 port=int(base.name if base.name.isdigit() else base.parent.name)
 for p in (base/'replay/multiplay').glob('*_multiplay_p*.wzrp'):
  if p.is_symlink() or p.stat().st_size or not p.is_file():continue
  ts=datetime.datetime.strptime(p.name[:15],'%Y%m%d_%H%M%S').replace(tzinfo=datetime.timezone.utc).timestamp()
  rows=db.execute("select id,closed-played from games where port=? and map='rbot' and played between ? and ?",(port,ts-3,ts+120)).fetchall()
  if len(rows)==1 and rows[0][1] is not None and 0<=rows[0][1]<600:empty.append(p)
print('confirmed IDs',sorted(targets),'remote',len(remote),'VPS files',sum(f.exists() for i in targets for f in files(i)),'old',len(oldfiles),'empty closed',len(empty))
if sys.argv[-1]!='apply':sys.exit()
assert sp.run(['systemctl','is-active','--quiet','rbbox.service']).returncode==3
if remote:
 sp.run(['sftp','-q','-b','-',*opts,'-P','23',host],input=''.join('rm archive/'+f+'\n' for f in remote),text=True,check=True,timeout=40)
after=inventory()
assert not any(map(match,after)) and not (before-after-set(remote))
print('Hetzner verified')
with (root/'lock').open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 assert a.verified()==ledger
 for i in targets:
  for f in files(i):
   if f.exists():
    assert f.is_file() and not f.is_symlink() and f.parent in [root,pub]
    f.unlink()
  for ext in ('.zip','.r4'):ledger.pop(str(i)+ext,None)
 def write(p,obj):
  owner=p.stat()
  temp=p.with_name(p.name+'.pruned')
  with temp.open('xb') as f:
   os.fchown(f.fileno(),owner.st_uid,owner.st_gid);os.fchmod(f.fileno(),owner.st_mode&0o777)
   f.write(a.encode(obj))
  temp.replace(p)
 write(root/'verified.json',ledger)
 index=json.load(open(pub/'index.json'))
 write(pub/'index.json',{k:v for k,v in index.items() if v['id'] not in targets})
 for p in oldfiles:p.unlink()
 for i in targets:allstats.pop(str(i),None)
 write(stats,allstats)
 for p in empty:
  if not p.is_symlink() and p.is_file() and not p.stat().st_size:p.unlink()
 assert not any(f.exists() for i in targets for f in files(i))
 print('VPS verified')
