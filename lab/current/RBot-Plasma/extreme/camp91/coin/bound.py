from pathlib import Path
import re,sys
for pid in Path('/proc').glob('[0-9]*'):
 try:
  if (pid/'comm').read_text().strip()!='wz':continue
  path=(pid/'fd/1').resolve()
  if path.parent!=Path(sys.argv[1]).resolve() or path.suffix!='.log':continue
  t=int(re.findall(r'^FIELD (\d+)',path.read_text(),re.M)[-1])
  if t>=int(sys.argv[2])*60000 and not path.with_suffix('.stopped').exists():
   print(path.name,t)
   path.with_suffix('.stopped').write_text(str(t))
   with (pid/'fd/0').open('wb') as f:f.write(b'shutdown now\n')
 except (FileNotFoundError,IndexError,ProcessLookupError):pass
