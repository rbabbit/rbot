import sys,json,gzip,shutil,concurrent.futures as cf
from pathlib import Path
sys.path.insert(0,'/job')
import render5 as r
r.GAME=Path('/game')
def save(stream,dest,*args):
 with gzip.open(dest,'wb',compresslevel=2) as f:shutil.copyfileobj(stream,f,1<<20)
r.encode=save
def work(i):
 dest=Path(f'v6/out/{i}.gz')
 if dest.exists():return
 z=next((p for p in [Path(f'{i}.zip'),Path(f'/archive/{i}.zip')] if p.exists()),None)
 if not z:return
 try:
  tmp=dest.with_suffix('.part')
  _,(t,rep)=r.convert(z,tmp,lambda:True)
  print(i,tmp.stat().st_size,t['scores'][-1])
  tmp.replace(dest)
 except Exception as e: print('error',i,repr(e))
Path('v6/out').mkdir(exist_ok=True)
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(work, list(dict.fromkeys([91,93]+[int(x['id']) for x in json.load(open('audit/index.json')).values()]))))
