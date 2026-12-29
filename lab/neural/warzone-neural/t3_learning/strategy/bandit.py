"""Match-level LinUCB over tech and army choices. History is the persistent state."""
import hashlib,itertools,json,math
import numpy as np

def strategies(families):
    # Every single family and ordered mixed pair in the native starting menu.
    # Style samples span costs, approach, spending and factory mix independently of names.
    rng=np.random.default_rng(2100)
    for n in (1,2):
        for keys in itertools.permutations(sorted(families),n):
            for _ in range(3):
                first=float(rng.uniform(.5,.7)) if n==2 else 1.
                yield dict(mix=dict(zip(keys,[first,1.-first])),style=rng.uniform(-1,1,5).tolist())

def context(history,n):
    seen=np.zeros(n)
    for r in history:
        if sum(r['enemy']):seen=.4*seen+.6*np.asarray(r['enemy'])
    return (seen/max(.001,seen.sum())).tolist()

def features(plan,ctx,families):
    weights=np.array([plan['mix'].get(k,0.) for k in families])
    style=np.array(plan['style'])
    pair=np.array([float(weights[i]>0 and weights[j]>0) for i,j in itertools.combinations(range(len(families)),2)])
    # Main effects + pair identity + interactions with prior sightings of this opponent.
    arm=np.r_[weights, .52*pair, .26*style]
    unit=arm/np.linalg.norm(arm)
    return np.r_[unit,np.outer(unit,ctx).ravel()]

def utility(outcome,score):
    # The terminal result dominates. Combat/structure exchanges distinguish defeats.
    k,l=score['kills'],score['droidsLost']
    s,t=score['structureKills'],score['structuresLost']
    return .65*outcome+.25*(k-l)/(k+l+10)+.10*(s-t)/(s+t+5)

def rank(families,all_families,history,ctx=None):
    if ctx is None:ctx=context(history,len(all_families))
    options=list(strategies(families))
    x=np.stack([features(p,ctx,families) for p in options])
    # Dual ridge form keeps the matrix small while the archive grows.
    if history:
        a=np.stack([features(r['plan'],r['context'],families) for r in history])
        confidence=np.array([max(.1,r['adherence']) for r in history])
        gram=a@a.T+np.diag(1/confidence)
        corr=x@a.T
        w=np.linalg.solve(gram,corr.T).T
        mean=w@np.array([r['reward'] for r in history])
        var=(x*x).sum(1)-(w*corr).sum(1)
    else:
        mean=np.zeros(len(x));var=(x*x).sum(1)
    # Stable seeded tie breaks. Re-running on the same history cannot rotate a strategy.
    tie=np.random.default_rng(731).permutation(len(options))
    ucb=mean+.33*np.sqrt(np.maximum(0,var))
    picks=sorted(range(len(options)),key=lambda i:(round(float(ucb[i]),9),int(tie[i])),reverse=True)
    return dict(context=ctx,ranked=[dict(plan=options[i],estimate=float(mean[i]),
         uncertainty=math.sqrt(max(0,float(var[i]))),score=float(ucb[i])) for i in picks])

def select(families,all_families,history):
    result=rank(families,all_families,history)
    if history:
        prev=history[-1]
        opposite=1 if prev['outcome']<=0 else -1
        # Compare the same context with only the last terminal outcome changed.
        changed=dict(prev,outcome=opposite,reward=utility(opposite,prev['score']))
        contrast=rank(families,all_families,history[:-1]+[changed],result['context'])
        result['alternative_result']=opposite
        result['alternative_plan']=contrast['ranked'][0]['plan']
        result['without_update']=rank(families,all_families,history[:-1],result['context'])['ranked'][0]['plan']
    return result