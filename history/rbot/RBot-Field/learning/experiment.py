from model import *
import threading,hashlib
lock=threading.Lock()
def save(p,obj):
 t=p.with_suffix('.tmp')
 t.write_text(json.dumps(obj));t.replace(p)
def fit():
 checkpoint=Path('checkpoint.json')
 if not checkpoint.exists():save(checkpoint,dict(model=zero(),games=[]))
 def run(i):
  with lock:
   model=json.loads(checkpoint.read_text())['model']
  opp=train[i%10//2];seed=120000+i
  cycle=i//10
  rng=random.Random(seed)
  forced=(cycle+i%2)%3 if cycle<3 else (rng.randrange(3) if rng.random()<.25 else -1)
  f=play('training',i,opp,seed,script(model,forced))
  r=result(f,opp,seed);r.update(version=model['n'],forced=forced)
  with lock:
   c=json.loads(checkpoint.read_text())
   learn(c['model'],r);c['games'].append(r);save(checkpoint,c)
   print(c['model']['n'],i,opp,r['policy'],r['outcome'],r['sec'],flush=True)
 done={r['id'] for r in json.loads(checkpoint.read_text())['games']}
 with cf.ThreadPoolExecutor(10) as ex:
  jobs=[ex.submit(run,i) for i in range(200) if i not in done]
  for f in cf.as_completed(jobs):
   if f.exception():
    for j in jobs:j.cancel()
   f.result()
 assert json.loads(checkpoint.read_text())['model']['n']==200
def evaluate():
 m=json.loads(Path('checkpoint.json').read_text())['model']
 assert m['n']==200
 Path('learned.js').write_text(script(m))
 Path('reset.js').write_text(script(zero()))
 def run(item):
  i,k=item
  op=(train+holdout)[(i%14)//2];seed=230000+i
  folder='test_'+k
  f=Path(folder)/f'{i}.log'
  if not f.exists() or 'exited normally' not in f.read_text(errors='replace'):
   f=play(folder,i,op,seed,None if k=='original' else Path(k+'.js').read_text())
  r=result(f,op,seed,k!='original')
  save(f.with_suffix('.json'),r)
  print(k,i,op,r['outcome'],r['sec'],flush=True)
 with cf.ThreadPoolExecutor(10) as ex:list(ex.map(run,[(i,k) for i in range(28) for k in ('original','reset','learned')]))
if __name__=='__main__':
 if sys.argv[1]=='train':fit()
 else:evaluate()
