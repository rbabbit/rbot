from pathlib import Path
import subprocess,time
pending=[0,2,3,5,6,7,8,9]
active=[]
while pending:
 live=sum(not p.with_suffix('.wzrp').exists() for f in ['guard','reserved'] for p in Path(f).glob('*.log'))
 if live<11:
  i=pending.pop(0)
  job=subprocess.Popen(['runuser','-u','punkech','--','python3','trials.py',str(i+1),'brand','reserved',str(i)])
  monitor=subprocess.Popen(['python3','limit.py','reserved',str(i),str(i+1)])
  active.append((job,monitor))
  print('Started',i,flush=True)
 time.sleep(2)
for job,monitor in active:
 job.wait()
 if monitor.poll() is None:monitor.terminate()
