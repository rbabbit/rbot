from fit import *
import statistics as st
def reward(r):
 # Reward wins. Within each outcome favour keeping production, eliminating opposing units and speed.
 return r['win']*(1+.22*max(0,1-r['sec']/1800))+.16*r['factories']/10+.23*r['kills']/max(1,r['lost']+r['kills'])+.06*r['front']/130
def estimate(games):
 # Hierarchical estimates: pooled observations as a weak prior in each context,
 # main effects for each choice and a separate residual for each full combination.
 def mean(rs,prior,n):
  return (sum(r['reward'] for r in rs)+n*prior)/(len(rs)+n)
 out=[]
 for c in range(5):
  local=[r for r in games if r['context']==c]
  base=mean(local,mean(games,.5,1),1)
  diffs=[]
  for j in range(4):
   row=[]
   for a in range(3):
    match=lambda r:r['actions'][j]==a
    pooled=mean([r for r in games if match(r)],.5,3)-mean(games,.5,3)
    row.append(mean([r for r in local if match(r)],base+.5*pooled,2)-base)
   diffs.append(row)
  scores=[]
  for i,act in enumerate(opts):
   prior=base+.55*sum(diffs[j][a] for j,a in enumerate(act))
   exact=[r for r in local if r['policy']==i]
   scores.append(mean(exact,prior,1.25))
  out.append(scores)
 return dict(n=len(games),w=out)
def save(path,data):
 tmp=path.with_suffix('.temp');tmp.write_text(json.dumps(data));tmp.replace(path)
def read(path):return json.loads(path.read_text())
def design(i):
 # Orthogonal array: all pairs of factors observed equally in nine arms.
 j=i//10%9;u,v=divmod(j,3)
 return opts.index((u,v,(u+v)%3,(u+2*v)%3))
def fit(folder,limit,seed):
 out=Path(folder);out.mkdir(exist_ok=True)
 ck=out/'memory.json'
 if not ck.exists():save(ck,dict(games=[],**estimate([])))
 lock=threading.Lock()
 def run(i):
  m=read(ck);opp=train[i%10//2]
  k=design(i) if i<90 else -1
  r=playgame(folder,i,opp,seed+i,m,k)
  r['reward']=reward(r)
  with lock:
   games=read(ck)['games']+[r];save(ck,dict(games=games,**estimate(games)))
   print(len(games),i,opp,r['context'],r['actions'],r['outcome'],r['sec'],flush=True)
 done={r['id'] for r in read(ck)['games']}
 with cf.ThreadPoolExecutor(10) as ex:
  jobs=[ex.submit(run,i) for i in range(limit) if i not in done]
  for f in cf.as_completed(jobs):
   if f.exception():
    for j in jobs:j.cancel()
   f.result()
def test(folder,dest,seed,opps,reps=4,mode='learned'):
 m=read(Path(folder)/'memory.json')
 assert estimate(m['games'])['w']==m['w']
 if mode=='reset':m=estimate([])
 if mode=='original':m=None
 if m:Path(dest+'.js').write_text(render(m))
 def run(i):
  opp=opps[(i//2)%len(opps)]
  p=Path(dest)/f'{i}.json'
  if not p.exists():save(p,playgame(dest,i,opp,seed+i,m))
  r=read(p)
  print(dest,i,opp,r.get('actions'),r['outcome'],r['sec'],flush=True)
 with cf.ThreadPoolExecutor(10) as ex:list(ex.map(run,range(len(opps)*reps)))
if __name__=='__main__':
 if sys.argv[1]=='fit':fit(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
 else:test(sys.argv[2],sys.argv[3],int(sys.argv[4]),train+holdout,int(sys.argv[5]),sys.argv[1])
