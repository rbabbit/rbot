from model import *
import itertools,threading
opts=list(itertools.product(range(3),repeat=4))
def initial():
 return dict(n=0,w=[[[0.]*8 for a in range(3)] for j in range(4)],games=[])
def render(m,k=-1):
 return 'const options='+json.dumps(opts)+',params='+json.dumps(m['w'])+',explore='+str(k)+';\n'+Path('brain.js').read_text()
def playgame(folder,i,opp,seed,m,k=-1):
 f=play(folder,i,opp,seed,render(m,k) if m else None)
 r=result(f,opp,seed,bool(m))
 if m:
  s=f.read_text()
  fields=[list(map(int,line.split())) for line in re.findall('^FIELD ([0-9 ]+)',s,re.M)]
  r.update(explore=k,n=m['n'],maxborg=max(x[2] for x in fields),retreats=fields[-1][5],hpv=max(x[7] for x in fields),front=max(x[3] for x in fields))
 return r
if __name__=='__main__':
 def pilot(i):
  r=playgame('pilot',i,train[i//2],370000+i,initial(),opts.index([(0,0,0,0),(1,1,1,1),(2,2,2,2)][i%3]))
  print(r,flush=True)
 with cf.ThreadPoolExecutor(10) as ex:list(ex.map(pilot,range(10)))
