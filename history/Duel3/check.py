import json,subprocess as sp,shutil,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(dir=root,ignore_cleanup_errors=True) as td:
 h=Path(td)
 for d in ('maps','multiplay'):shutil.copytree(root/'profile'/d,h/d)
 (h/'tests').mkdir()
 shutil.copyfile(root/'profile/autohost/duel3.json',h/'tests/check.json')
 (h/'config').write_text('[General]\nlobbyserver=http://127.0.0.1:19999\nportMapping=0\n')
 cmd=[str(root.parent/'External/Game/bin/warzone2100.exe'),'--configdir='+td,'--skirmish=check.json','--autogame','--nosound','--headless','--portmapping=false','--gamelog-output=cmdinterface','--enablecmdinterface=stdin','--gamelog-frameinterval=10','--gametimelimit=2']
 with (root/'offline.log').open('wb') as f:
  p=sp.Popen(cmd,cwd=h,stdin=sp.PIPE,stdout=f,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
  try:p.wait(100)
  except sp.TimeoutExpired:p.terminate();p.wait()
 print(p.returncode)
