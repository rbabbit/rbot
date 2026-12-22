from pathlib import Path
import sys
sys.path.insert(1,'/job/v6/live')
import render6 as r
r.GAME=Path('/game')
for i in (84,91):
 p=Path(f'v6/{i}.future')
 n,(t,rep)=r.convert(Path(f'{i}.zip'),p,lambda:True)
 print(n,p.stat().st_size,t['scores'][-1])
