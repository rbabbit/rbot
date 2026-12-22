import re
from pathlib import Path
for v in ['rox','camp']:
 for p in sorted(Path(v).glob('*.log'),key=lambda p:int(p.stem)):
  s=p.read_text()
  if 'exited normally' in s:continue
  a=re.findall('^FIELD (.*)',s,re.M)
  print(p, a[-1] if a else '',end=' ')
  print([l.split('|')[4:6] for l in s.splitlines() if re.match('^ [01] [|]',l)][-2:])
