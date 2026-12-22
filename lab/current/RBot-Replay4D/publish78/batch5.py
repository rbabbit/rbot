from pack5 import encode
import zipfile,json,concurrent.futures
from pathlib import Path
def job(f):
 d=Path(f.stem);v=Path(f.stem+'.r4')
 with zipfile.ZipFile(f) as z:raw=z.read(z.namelist()[0])
 t=json.loads(raw[-4-int.from_bytes(raw[-4:],'big'):-4])['gameTimeElapsed']/1000
 try:
  with (d/'world.txt').open('rb') as stream:n=encode(stream,v,t)
  print(f,n,v.stat().st_size,flush=True)
 except Exception as e:print('ERR',f,e,flush=True)
with concurrent.futures.ProcessPoolExecutor(5) as e:list(e.map(job,sorted(Path('.').glob('*.zip'),key=lambda x:-x.stat().st_size)))
