import subprocess,os,shutil,tempfile
from pathlib import Path
T=Path.home()/'tmp.wy37k6CV7e'
r=Path(__file__).resolve().parent.parent/'Volley-4.7/BFC'
d=Path(__file__).resolve().parent
ps=[]
import sys,concurrent.futures
def play(n):
 j=n%2
 h=Path(tempfile.mkdtemp(prefix='bfc-'))
 src=r/'CannonV2'/('match'+str(j))
 for f in ['tests','maps','multiplay']:shutil.copytree(src/f,h/f)
 import zipfile
 with zipfile.ZipFile(d/'rbot.wz') as z:
  for ext in ['js','json']:
   file='multiplay/skirmish/rbot.'+ext
   (h/file).write_bytes(z.read(file))
 cfg=h/'tests/test.json'
 cfg.write_text(cfg.read_text().replace('volley','rbot'))
 for ai in ['rbot','bfc_trainer']:
  f=h/('multiplay/skirmish/'+ai+'.js')
  if ai=='rbot':
   text=f.read_text()
   assert text.count('function eventDroidBuilt(d,factory){')==1
   f.write_text(text.replace('function eventDroidBuilt(d,factory){','function eventDroidBuilt(d,factory){'+chr(10)+'   if(d.player===me && d.weapons.length) debug("ARMED "+me+" "+d.id+" "+gameTime+" "+d.droidType+" "+d.weapons[0].id+" "+d.name);'))
   continue
  with f.open('a') as out:
   out.write("""
function eventDroidBuilt(d,fac){
 if(d.player===me && d.weapons.length) debug("ARMED "+me+" "+d.id+" "+gameTime+" "+d.droidType+" "+d.weapons[0].id+" "+d.name);
}
""")
 (h/'local.gdb').write_text((r.parent.parent/'DumbBot-Lab/local.gdb').read_text().replace('OPPONENT',['rbot','bfc_trainer'][j]))
 cmd=[str(T/'debugger/usr/bin/gdb'),'-nx','-batch','-x','local.gdb','--args',str(T/'wz'),'--datadir='+str(T/'data'),'--configdir='+str(h),'--skirmish=test.json','--autogame','--headless','--nosound','--enablecmdinterface=stdin','--gamelog-output=cmdinterface','--gamelog-frameinterval=30','--portmapping=false']
 import time
 time.sleep((n-int(sys.argv[1]))%5*2.5)
 p=subprocess.Popen(cmd,cwd=h,env=dict(os.environ,HOME=str(h),LD_LIBRARY_PATH=str(T/'lib')+':'+str(T/'debugger/usr/lib/x86_64-linux-gnu')),stdout=open(d/f'{sys.argv[3]}/{n}.log','wb'),stderr=subprocess.STDOUT,stdin=subprocess.PIPE)

 print(n,h,flush=True)

 try:p.wait(600)
 except subprocess.TimeoutExpired:p.stdin.write(b'shutdown now\n');p.stdin.flush();p.wait(15)
 for f in h.rglob('*.wzrp'):shutil.copy(f,d/f'{sys.argv[3]}/{n}.wzrp')

 for f in (h/'logs').glob('*.log'):shutil.copy(f,d/sys.argv[3]/(str(n)+'-'+f.name))
 print('finished',n,p.returncode,flush=True)
with concurrent.futures.ThreadPoolExecutor(5) as ex:list(ex.map(play,range(int(sys.argv[1]),int(sys.argv[2]))))
