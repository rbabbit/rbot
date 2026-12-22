import os,sys
from pathlib import Path
for p in Path('/proc').glob('[0-9]*'):
 try:
  if (p/'comm').read_text().strip()=='wz' and os.readlink(p/'fd/1') in [str(Path.cwd()/v/'0.log') for v in sys.argv[1:]]:
   fd=os.open(p/'fd/0',os.O_WRONLY|os.O_NONBLOCK)
   os.write(fd,b'shutdown now\n')
   os.close(fd)
 except FileNotFoundError:pass
