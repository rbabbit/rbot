from pathlib import Path
import hashlib,json,os,struct,shutil,fcntl,subprocess
a=Path('/var/lib/rbarchive')
web=Path('/srv/wz2100/public/bot')
auto=Path('/opt/opa-3v3/auto')
manifest=json.load(open('manifest.json'))
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,f,owned=False):
 tmp=f.with_name(f.name+'.v6tmp')
 shutil.copyfile(p,tmp);tmp.chmod(0o644)
 if owned:shutil.chown(tmp,'opa-3v3','opa-3v3')
 tmp.replace(f)
assert (web/'watch.html').read_bytes()==Path('live/watch.html').read_bytes()
assert (web/'index.html').read_bytes()==Path('live/index.html').read_bytes()
assert (auto/'render5.py').read_bytes()==Path('live/render5.py').read_bytes()
assert (web/'v5/battle1/board.js').read_bytes()==Path('live/battle.js').read_bytes()
assert not (web/'v5/replay6').exists()
assert a.is_mount() and not (a/'render.part').exists()
for name,r in manifest.items():
 assert Path(name.split('.')[0]+'.ok').read_text()==r['sha']
assert not subprocess.run(['systemctl','is-active','--quiet','rbbox','rb4']).returncode==0
with (a/'lock').open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 ledger=json.loads((a/'verified.json').read_bytes())
 Path('before.json').write_bytes((a/'verified.json').read_bytes())
 assert set(k for k in ledger if k.endswith('.r4'))==set(manifest)
 assert not any(p.name not in manifest for p in (a/'public').glob('*.r4'))
 cached=[]
 for name,r in manifest.items():
  v=ledger[name];assert v['sha']==r['old']
  p=a/'public'/name
  if p.exists():
   assert digest(p)==v['sha']
   tmp=a/('new-'+name)
   shutil.copyfile(p,tmp)
   with tmp.open('ab') as fp:fp.write(Path(p.stem+'.v6').read_bytes());fp.write(struct.pack('<I4s',v['size'],b'RB6\0'))
   assert digest(tmp)==r['sha']
   shutil.chown(tmp,'opa-3v3','opa-3v3');tmp.chmod(0o644)
   os.utime(tmp,ns=(v['stamp'],v['stamp']))
   cached.append((tmp,p))
  v.update(size=r['size'],sha=r['sha'])
 Path('after.json').write_text(json.dumps(ledger,separators=(',',':')))
 shutil.copytree('prod',web/'v5/replay6')
 for f in (web/'v5/replay6').iterdir():f.chmod(0o644)
 (web/'v5/replay6').chmod(0o755)
 publish('watch.prod',web/'watch.html')
 for tmp,p in cached:tmp.replace(p)
 publish('after.json',a/'verified.json',True)
 publish('index.prod',web/'index.html')
 publish('render6.py',auto/'render5.py')
 (a/'refresh').touch()
 print('published',len(ledger),len(cached))
