from policy import *
import sqlite3,time,fcntl,shutil
import motion, five_policy as five
from duel import duel,APP
def idle(start=False):
 avail=int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])
 return (ROOT/'idle').exists() and not (ROOT/'request').exists() and avail>(335000 if start else 106000) and os.getloadavg()[0]<(0.65 if start else 2.0) and shutil.disk_usage(ROOT).free>24*1024**2 and shutil.disk_usage('/opt').free>1024**3
def headroom():
 return (int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])>280000
         and os.getloadavg()[0]<.62 and shutil.disk_usage(ROOT).free>24*1024**2
         and shutil.disk_usage('/opt').free>1024**3)
def pending():
 return any(d['trial'] or d['queue'] for d in map(motion.state,motion.FILES))
def tick():
 if not idle(True):return
 candidates=[(d['updated'],style,d) for style in motion.FILES for d in [motion.state(style)] if d['trial'] or d['queue']]
 if not candidates:return
 _,style,d=min(candidates)
 if not d['trial']:
  candidate=d['queue'].pop(0)
  assert sum(x!=y for x,y in zip(candidate,d['champ']))==1
  d['trial']=dict(base=d['champ'],candidate=candidate,seed=int.from_bytes(os.urandom(3),'big'),scores=[],fails=0)
 t=d['trial'];assert t['base']==d['champ']
 d['updated']=time.time()
 if t['fails']>=3:
  d.update(trial=None,last='Test failed. Kept champion')
  motion.save(style,d);return
 t['fails']+=1;motion.save(style,d)
 scores=t['scores'];idx=len(scores);side=idx%2
 scripts=[motion.code(style,k) for k in (t['candidate'],t['base'])]
 try:
  if style==five.STYLE:
   from trial5 import compare
   compare(d,t,scripts,duel,idle)
   motion.save(style,d)
   return
  win=duel(*scripts[::1-2*side],t['seed']+idx//2,ok=idle)
 except InterruptedError:
  t['fails']-=1;motion.save(style,d);return
 if not idle():return
 t['fails']=0;scores.append(int(win==side))
 if len(scores)-sum(scores)>1:
  d.update(trial=None,last='Kept champion')
 elif len(scores)==8:
  d.update(champ=t['candidate'],previous=t['base'],recent=[],trial=None,queue=[],last='Promoted '+str(sum(scores))+'/8')
 motion.save(style,d)
 print('Movement trial',style,scores,d['last'],flush=True)
if __name__=='__main__':
 with (ROOT/'gate').open('a') as gate:
  try:fcntl.flock(gate,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit
  ticket=read('ticket.json',{})
  if ticket:
   ticket['running']=True
   save('ticket.json',ticket)
  try:
   if ticket:
    for _ in range(12):
     if idle(True) or not idle():break
     time.sleep(1)
   tick()
  finally:
   if ticket and read('ticket.json',{}).get('token')==ticket['token']:
    (ROOT/'ticket.json').unlink(missing_ok=True)
