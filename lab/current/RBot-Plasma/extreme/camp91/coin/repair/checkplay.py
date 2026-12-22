import time
from pathlib import Path
import sys,concurrent.futures
exec(Path('audit.py').read_text().split('rows=[]')[0])
done=set()
with concurrent.futures.ThreadPoolExecutor(3) as pool:
 for _ in range(180):
  for p in v.glob('*.log'):
   if p in done:continue
   s=p.read_text()
   if 'exited normally' in s:
    done.add(p)
    if 'Assert in Warzone' in s or p.stem in ('0','2'):
     pool.submit(verify,p)
  if len(done)==25:break
  time.sleep(3)
