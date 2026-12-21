from pathlib import Path
import zipfile,json
here=Path.cwd()
base=here.parents[1]
with zipfile.ZipFile('RBot-Training.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in base.rglob('*'):
  if not p.is_file():continue
  if base/'combat' in p.parents:
   if p.suffix not in ('.json','.js','.py','.csv','.md','.sh','.out'):continue
   if 'defend' in p.parts or p.name=='defend.out':continue
  elif p.parent==base:
   if p.suffix not in ('.py','.js'):continue
  elif p!=base/'first/memory.json':continue
  z.write(p,p.relative_to(base))
with zipfile.ZipFile('RBot-Training.zip') as z:
 assert z.testzip() is None and z.read('combat/second/evalB.js')==Path('evalB.js').read_bytes()
 print(len(z.namelist()),'files')
