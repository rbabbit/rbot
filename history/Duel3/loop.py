import subprocess as sp,shutil,time,os,json,threading
from pathlib import Path
h=Path('/tmp/h');v=Path('/tmp/v')
shutil.copytree('profile',h);v.mkdir()
def launch(d,*args):
 (d/'config').write_text('[General]\nplayerName='+d.name+'\nlobbyserver=http://127.0.0.1:19999\nportMapping=0\n')
 p=sp.Popen(['/test/arena3' if d==h else '/kit/wz','--datadir=/kit/data','--configdir='+str(d),'--headless','--nosound','--portmapping=false','--enablecmdinterface=stdin','--gamelog-output=log','--gamelog-frameinterval=10',*args],stdin=sp.PIPE,stdout=open(d.name+'.log','w'),stderr=sp.STDOUT,env=dict(os.environ,HOME=str(d),LD_LIBRARY_PATH='/kit/lib'),cwd=d)
 return p
a=launch(h,'--autohost=duel3.json','--gameport=25466','--startplayers=1')
b=None
for i in range(100):
 if a.poll()!=None:break
 a.stdin.write(b'status\n');a.stdin.flush()
 time.sleep(.5)
 s=Path('h.log').read_text(errors='replace')
 if b==None and '__WZROOMSTATUS__' in s:
  b=launch(v,'--autogame','--spectate=127.0.0.1:25466')
 if b and b.poll()!=None:break
 if b and 'gameTime: 30' in Path('v.log').read_text(errors='replace'):break
for d in [h,v]:
 for f in (d/'logs').glob('gamelog*'):shutil.copyfile(f,d.name+'.json')
for p in [a,b]:
 if p and p.poll()==None:p.terminate()

