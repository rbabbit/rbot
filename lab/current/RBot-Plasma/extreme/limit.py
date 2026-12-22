from pathlib import Path
import time,os,re
import sys
paths=[Path(sys.argv[1]+f"/{i}.log") for i in range(int(sys.argv[2]),int(sys.argv[3]))]
while paths:
 for f in paths[:]:
  if not f.exists():continue
  s=f.read_text()
  row=re.findall('^EXT (.*)',s,re.M)
  if not row: continue
  t=int(row[-1].split()[0])
  bombs=re.findall('^BOMB (\\d+)',s,re.M)
  if (f.with_suffix('.wzrp')).exists() or 'exited normally' in s:
   print('finished',f,flush=True);paths.remove(f)
  elif (bombs and t-int(bombs[0])>=900000) or t>8500000:
   for p in Path('/proc').glob('[0-9]*'):
    try:
     if (p/'comm').read_text().strip()=='wz' and os.readlink(p/'fd/1')==str(f.absolute()):
      fd=os.open(p/'fd/0',os.O_WRONLY|os.O_NONBLOCK)
      os.write(fd,b'shutdown now\n')
      os.close(fd)
      print('stopped',f,t,flush=True)
    except FileNotFoundError:pass
 time.sleep(2)
