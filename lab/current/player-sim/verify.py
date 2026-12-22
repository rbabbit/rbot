import os,shutil,threading,subprocess,time,json,sys,queue
from pathlib import Path
import banter
P=Path('/sim')
twin=sys.argv[1]=='two'
banter.DB.parent.mkdir(exist_ok=True,parents=True)
cfg=json.loads(Path('/kit/duel.json').read_text())
if twin:cfg['player_0']={'position':0,'team':0}
proc=[]
def launch(role,name):
 h=Path('/tmp',role)
 for sub in ['maps','autohost','multiplay/skirmish']:(h/sub).mkdir(parents=True,exist_ok=True)
 shutil.copy('/kit/map.wz',h/'maps/2c-RO_1v1Full_FIX.wz')
 (h/'config').write_text('[General]\nplayerName='+name+'\nlobbyserver=http://127.0.0.1:19999\nportMapping=0\n')
 host=role=='host'
 if host:
  (h/'autohost/duel.json').write_text(json.dumps(cfg))
  (h/'multiplay/skirmish/rbot3.js').write_bytes((P/'controller.js').read_bytes())
  (h/'multiplay/skirmish/rbot3.json').write_text('{"AI":{"name":"RBot","js":"rbot3.js","tip":"Test"}}')
  (h/'autohost/duel.json').write_text(json.dumps(cfg).replace('RBot.js','rbot3.js'))
  cmd=['/kit/wz','--autohost=duel.json','--gametimelimit=90','--gameport=25466','--startplayers='+('2' if twin else '1'),'--enablecmdinterface=stdin']
 else:cmd=['/sim/engine','--join=127.0.0.1:25466']
 sess=banter.Session(h if host else None)
 p=subprocess.Popen(cmd+['--datadir=/kit/data','--configdir='+str(h),'--headless','--nosound','--portmapping=false','--gamelog-output=log,cmdinterface'],cwd=h,env=dict(os.environ,HOME=str(h),LD_LIBRARY_PATH='/kit/lib'),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.PIPE,text=True,errors='replace')
 proc.append(p)
 def reader():
  with (P/(sys.argv[1]+role+'.log')).open('w') as log:
   for line in p.stdout:
    if not (host and twin):sess.feed(line)
    log.write(line);log.flush()
 threading.Thread(target=reader,daemon=True).start()
 return sess
try:
 old=banter.records();a=launch('host','Test')
 for i in range(100):
  if 'Opening listening socket' in (P/(sys.argv[1]+'host.log')).read_text():break
  time.sleep(.1)
 b=launch("one",os.environ.get("N","Mango"));c=launch('two','Orchid') if twin else a
 for i in range(90):
  if b.sent and c.sent if twin else a.sent:break
  if any(p.poll()!=None for p in proc):break
  time.sleep(.5)
 for v in ([b,c] if twin else [a]):print('key',bool(v.key),'slot',v.seat,'sent',v.sent)
 print("memory",len(banter.records()))
 for v in ([b,c] if twin else [a]):
  assert v.key and v.sent and (not old or v.key in old)
  assert (12<=int(next(iter(v.sent)),16)<24) if old else (int(next(iter(v.sent)),16)<12)
 time.sleep(1)
finally:
 for p in proc:p.terminate()
