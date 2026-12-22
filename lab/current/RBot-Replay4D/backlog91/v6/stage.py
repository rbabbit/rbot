import os,json,hashlib,struct,sys,time,subprocess as sp
from pathlib import Path
sys.path.insert(0,'/opt/opa-3v3/auto')
import render5
root=Path('/var/lib/rbarchive')
args=['-i','/root/.ssh/rbot_storage','-oBatchMode=yes','-oIdentitiesOnly=yes','-oStrictHostKeyChecking=yes','-oUserKnownHostsFile=/opt/opa-3v3/auto/box.host','-oControlPath=/root/replay6stage/sock','-oControlMaster=auto','-oControlPersist=25','-oConnectTimeout=8']
host='u651578-sub1@u651578-sub1.your-storagebox.de'
def idle():
 while not render5.quiet():time.sleep(10)
def send(cmd):
 idle()
 sp.run(['sftp','-q','-l','18000','-b','-','-P','23',*args,host],input=(cmd+'\n').encode(),check=True,stdout=sp.DEVNULL,timeout=160)
def verify(path,h):
 idle()
 assert sp.check_output(['ssh','-p','23',*args,host,'sha256sum '+path],timeout=90).decode().split()[0]==h
for name,r in json.load(open('manifest.json')).items():
 i=name.split('.')[0];h=r['sha'];path='archive/'+i+'-'+h+'.r4'
 if Path(i+'.ok').exists() and Path(i+'.ok').read_text()==h:continue
 local=root/'public'/name
 tmp=Path('temp.r4')
 if local.exists():tmp.write_bytes(local.read_bytes())
 else:send('get archive/'+i+'-'+r['old']+'.r4 temp.r4')
 base=tmp.stat().st_size
 with tmp.open('ab') as fp:fp.write(Path(i+'.v6').read_bytes());fp.write(struct.pack('<I4s',base,b'RB6\0'))
 assert tmp.stat().st_size==r['size'] and hashlib.file_digest(tmp.open('rb'),'sha256').hexdigest()==h
 send('put temp.r4 '+path)
 verify(path,h)
 Path(i+'.ok').write_text(h)
 tmp.unlink()
 print('verified',i,flush=True)
