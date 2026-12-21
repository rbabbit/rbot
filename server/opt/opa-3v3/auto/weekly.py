from pathlib import Path
import time,shutil,fcntl
from policy import ROOT
def clean(root,old):
 cutoff=time.time()-7*86400
 for parent in [root/'2181',root/'2182',old/'2181/rbot',old/'2182/rbot']:
  if parent.is_symlink():continue
  for name in ['logs','replay/multiplay','replay/skirmish']:
   folder=parent/name
   if not folder.resolve().is_relative_to(parent.resolve()) or folder.is_symlink():continue
   for f in folder.glob('*'):
    if f.is_file() and not f.is_symlink() and f.suffix in ('.log','.txt','.wzrp') and f.stat().st_mtime<cutoff:f.unlink()
 for d in root.glob('rbot-*'):
  if d.is_dir() and not d.is_symlink() and d.stat().st_mtime<cutoff:shutil.rmtree(d)
if __name__=='__main__':
 with (ROOT/'gate').open('a') as g:
  if not (ROOT/'idle').exists():raise SystemExit
  try:fcntl.flock(g,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit
  stamp=ROOT/'cleaned'
  if not stamp.exists() or stamp.stat().st_mtime<time.time()-604800:
   clean(ROOT,Path('/var/lib/opa-3v3'));stamp.touch()
