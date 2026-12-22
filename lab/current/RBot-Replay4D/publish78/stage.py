import sys,os,tarfile,json,hashlib,subprocess as sp,shutil,tempfile
from pathlib import Path
os.environ['CREDENTIALS_DIRECTORY']='/root/upgrade5'
sys.path.insert(0,'/opt/opa-3v3/auto')
import rbbox as b
b.OPTIONS[3]='/root/.ssh/rbot_storage'
b.OPTIONS.extend(['-oControlMaster=auto','-oControlPersist=20','-oControlPath=/root/upgrade5/sock'])
manifest=json.load(open('manifest.json'))
fparent=tarfile.open(fileobj=sys.stdin.buffer,mode='r|')
for f in fparent:
 name=f.name
 h,size,ziphash=manifest[name]
 assert b.ledger()[name.split('.')[0]+'.zip']['sha']==ziphash and f.size==size and size<=32*1024**2
 if Path(name+'.ok').exists():continue
 dest=b.remote(name,h)
 with tempfile.NamedTemporaryFile(dir=b.ROOT) as out:
  with fparent.extractfile(f) as src:shutil.copyfileobj(src,out)
  out.flush()
  assert b.digest(Path(out.name))==h
  b.run(['sftp','-q','-b','-',*b.OPTIONS,b.HOST],('put '+out.name+' '+dest+'\n').encode())
  assert b.ssh('sha256sum '+dest).decode().split()[0]==h
  Path(name+'.ok').write_text(h);print(name,'verified',flush=True)
