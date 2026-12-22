from pathlib import Path
import sys
D0=Path('/mnt/c/timerApp/rbot/RBot-Field')
s=(D0/'learning/tactics/combat/second/thousand/bfc100/arena.py').read_text().split('if __name__')[0]
exec(s.replace("Path.home()","Path('/home/punkech')").replace('D=Path.cwd().parent.parent.parent.parent.parent.parent','D=D0').replace("'--gametimelimit=30',","").replace('p.wait(530)','p.wait()'))
def run(job):
 v,i=job
 while len(list(Path("/proc").glob("[0-9]*/exe"))) and int(sp.check_output(["bash","-c","pgrep -cx wz || true"]))>=14:time.sleep(3+i%4)
 code=Path(v+".js").read_text()
 p=play(v,i,'black' if v=='camp' else 'bfc_trainer',949000+i,code)
 s=p.read_text()
 try:
  x=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
  a=x['playerData'][i%2]
  assert 'exited normally' in s and not any(x in s for x in ('error   |','Uncaught exception','Assert in Warzone')) and a['ai']['scriptName']=='adaptive.js'
  print(v,i,a['usertype'],x['gameTime']//1000,a['kills'],a['droidsLost'],flush=True)
 except:print(v,i,'check',flush=True)
with cf.ThreadPoolExecutor(9) as pool:list(pool.map(run,[(v,i) for v in ["rox","camp"] for i in range(25)]))
