"""Learn 30s changes in armed health from archived training games only.
Targets include actual production and repairs. No enemy kill estimates or victory labels."""
from native import *
import numpy as np
INITIAL=PROJECT.parent/'t4-command'
OUT=INITIAL if '--initial' in sys.argv else PROJECT.parent/'t4-command-verified'
def features(v,prev):
    assert len(v)==len(prev)==26
    hp=v[3]*150*v[6];old=prev[3]*150*prev[6]
    return [v[3],v[5],v[6],v[9],v[10],abs(v[8]-v[23]),v[11],abs(v[8]-v[13]) if v[11] else 1.,
            min(1,max(0,v[1]-v[2])),min(v[18],v[19]),(hp-old)/30,(v[11]-prev[11])]
def predict(m,x):
    x=np.clip((np.asarray(x)-m['mu'])/m['sd'],-3,3)
    return np.tanh(x@np.array(m['w']).T+m['b'])@m['v']+m['c']
def samples():
    records=read(ROOT/'battlefield-1000/memory.json')['results']
    records=sorted([r for r in records if r['learned'] and 'CANNON' in r['plan']['mix']],key=lambda r:r['num'])
    data=[];sources=[]
    for j,r in enumerate(records):
        p=Path(r['job'])
        assert sha(p/'match.wzrp')==r['replay']
        with zipfile.ZipFile(p/'bot.wz') as z:
            src=z.read('multiplay/skirmish/rbot3.js').decode()
            assert 'home.x/37,home.y/150,goal.x/37,goal.y/150' in src
            assert 'units.length/150' in src and 'avg(units,d=>d.health)/100' in src
        log=p/'rbot3.0.log'
        frames={t:v for t,v,_ in (json.loads(l[6:]) for l in log.open(encoding='utf8') if l.startswith('FRAME@'))}
        subset='validation' if j%5==0 else 'train'
        added=0
        for t,v in list(frames.items())[::3]:
            if v[3]*150<12 or t-15000 not in frames or t+30000 not in frames:continue
            future=frames[t+30000]
            y=(future[3]*future[6]-v[3]*v[6])*150
            data.append([r['num'],t,*features(v,frames[t-15000]),y,int(subset=='validation')])
            added+=1
        assert added
        sources.append(dict(num=r['num'],replay=r['replay'],log=sha(log),samples=added,subset=subset,outcome=r['outcome']))
    assert len({p['replay'] for p in sources})==len(sources)
    old=np.load(INITIAL/'training.npz')['rows']
    new=np.array(data)
    assert sources==read(INITIAL/'sources.json') and np.array_equal(np.delete(old,7,axis=1),np.delete(new,7,axis=1))
    assert np.any(old[:,7]!=new[:,7])
    save(OUT/'sources.json',sources)
    np.savez_compressed(OUT/'training.npz',rows=np.array(data))
def fit():
    rows=np.load(OUT/'training.npz')['rows']
    train=rows[rows[:,-1]==0];valid=rows[rows[:,-1]==1]
    assert not set(train[:,0])&set(valid[:,0])
    X=train[:,2:-2];mu=X.mean(0);sd=X.std(0).clip(.05)
    X=np.clip((X-mu)/sd,-3,3);y=train[:,-2]/20.
    rng=np.random.default_rng(417);w=rng.normal(0,.23,(12,18));b=np.zeros(18);v=rng.normal(0,.1,18);c=np.zeros(1)
    pars=[w,b,v,c];m=[np.zeros_like(p) for p in pars];s=[u.copy() for u in m];step=0
    for epoch in range(38):
        for idx in np.array_split(rng.permutation(len(y)),max(1,len(y)//192)):
            a=X[idx];h=np.tanh(a@w+b);e=(h@v+c-y[idx]).clip(-1,1)/len(idx)
            d=(e[:,None]*v)*(1-h*h)
            grad=[a.T@d+.0006*w,d.sum(0),h.T@e+.0006*v,e.sum()]
            step+=1
            for p,u,z,g in zip(pars,m,s,grad):
                u*=.9;u+=.1*g;z*=.999;z+=.001*g*g
                p-=.003*(u/(1-.9**step))/(np.sqrt(z/(1-.999**step))+1e-8)
    model=dict(mu=mu.tolist(),sd=sd.tolist(),w=w.T.tolist(),b=b.tolist(),v=(v*20).tolist(),c=float(c[0]*20))
    save(OUT/'model.json',model)
    scores={}
    for name,a in [('train',train),('validation',valid),('contact',valid[valid[:,8]>0])]:
        predicted=predict(model,a[:,2:-2]);actual=a[:,-2]
        scores[name]=dict(games=len(set(a[:,0])),n=len(a),mae=float(np.mean(abs(predicted-actual))),
            current=float(np.mean(abs(actual))),trend=float(np.mean(abs(actual-60*a[:,12]))))
    print(scores)
    save(OUT/'fit.json',scores)
if __name__=='__main__':
    assert OUT!=INITIAL
    OUT.mkdir(exist_ok=True)
    assert not list(OUT.glob('game*/launch.json'))
    if not (OUT/'training.npz').exists():samples()
    fit()