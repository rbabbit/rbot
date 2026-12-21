from arena import *
import re,random,math
zero=lambda:dict(n=0,w=[[0.]*10 for _ in range(3)],P=[[[float(i==j)*4 for i in range(10)] for j in range(10)] for a in range(3)])
def script(m,force=-1):
 s=Path('frozen.js').read_text()
 return 'const weights='+json.dumps(m['w'])+',forced='+str(force)+';\n'+Path('decision.js').read_text()+s.replace(' if(!released)counterRaid',' chooseCommitment(army,foes,planes);\n if(!released)counterRaid')
def result(f,opp,seed,adaptive=True):
 s=f.read_text(errors='replace')
 assert 'exited normally' in s and 'Local AI loaded 1' in s and 'Fixture seed '+str(seed) in s and not re.search(r'error +\||Uncaught exception|fatal +\|',s),f
 r=json.JSONDecoder().raw_decode(re.findall('__REPORTextended__(.+)',s)[-1])[0]
 i=int(f.stem)%2
 p,b=r['playerData'][i],r['playerData'][1-i]
 assert p['ai']['scriptName']==('adaptive.js' if adaptive else 'frozen.js') and b['ai']['scriptName']==opp+'.js'
 assert r['game']['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
 assert f.with_suffix('.wzrp').stat().st_size>10000
 fac=[int(t) for t in re.findall('^ '+str(i)+r' \|.*?\((\d+)/',s,re.M)]
 t=r['gameTime']/1000
 y=int(p['usertype']=='winner')
 rec=dict(id=int(f.stem),seed=seed,opp=opp,side=i,win=y,outcome=p['usertype'],sec=t,factories=fac[-1],kills=p['kills'],lost=p['droidsLost'],research=p['researchComplete'])
 if adaptive:rec.update(json.JSONDecoder().raw_decode(re.findall('^LEARN (.+)',s,re.M)[0])[0])
 return rec
def learn(m,r):
 # Recursive least squares with a ridge prior per action. Victory dominates the tie-breaks.
 x=r['x'];a=r['policy'];w=m['w'][a];P=m['P'][a]
 dot=lambda x,y:sum(i*j for i,j in zip(x,y))
 v=[dot(row,x) for row in P];den=1+dot(x,v)
 reward=r['win']*(1+.25*max(0,1-r['sec']/1800)+.10*r['factories']/10)
 err=reward-dot(w,x)
 for i in range(len(x)):
  w[i]+=v[i]*err/den
  for j in range(len(x)):P[i][j]-=v[i]*v[j]/den
 m['n']+=1
