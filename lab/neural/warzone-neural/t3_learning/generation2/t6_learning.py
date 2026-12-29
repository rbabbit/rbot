"""Derived from t5_learning + timing_train for the wider T6 networks. Outcome-based training on sampled, executed decisions. No updates from comparison games."""
import copy, math
from pathlib import Path
from collections import Counter
from t6_build import *
from timing_train import update,prob,outcome_reward
def params(net):
    return {'w':np.asarray(net['w']),'b':np.asarray(net['b']),
            **{k:np.asarray(net['out'][k]) for k in PERIOD},
            **{k+'Bias':np.asarray(net['c'][k]) for k in PERIOD}}
def logits(w,x,k):
    h=np.tanh(x@w['w'].T+w['b'])
    y=h@w[k].T+w[k+'Bias']
    exp=np.exp(y-y.max(axis=-1,keepdims=True))
    return h,exp/exp.sum(axis=-1,keepdims=True)
def valid(net,proposals,uses,seed):
    rng=policy_seed(seed)
    w=params(net);record={};used=[];last={}
    for t,i,k,a,x,p,u in proposals:
        rng=rng*16807%2147483647
        assert i==len(record)+1 and len(x)==len(net['w'][0]) and t>=last.get(k,0)
        last[k]=t+PERIOD[k]
        assert abs(u-rng/2147483647)<1e-10
        _,probs=logits(w,np.asarray(x),k)
        assert np.max(np.abs(probs-p))<1e-9 and a==int(np.searchsorted(np.cumsum(p),u,side='right'))
        record[i]=[t,k,a,x,p]
    for time,i,k,receipt in uses:
        t,action,a,x,p=record.pop(i)
        assert k==action and t<=time<t+PERIOD[k] and receipt
        used.append([k,a,x,p])
    return used

def train(state,games):
    assert 2<=len(games)<=8 and all(g[0]['phase']=='train' and g[0]['label']=='T6' for g in games)
    # Retain the timing optimizer and its accumulated moments from the cutover.
    newer,delta=(update(state['timing'],[(r,seq) for r,seq,_ in games])
                 if any(seq for _,seq,_ in games) else (state['timing'],0.))
    out=copy.deepcopy(state);out['timing']=newer
    w=params(state['extra'])
    m,v=[arrays(state[k]) for k in ('m','v')]
    rewards=np.array([outcome_reward(r) for r,_,_ in games])
    advantage=.85*(rewards-(rewards.sum()-rewards)/(len(games)-1))+.15*rewards
    groups={}
    for k in PERIOD:
        rows=[(a,x,p,r) for r,(_,_,choices) in zip(advantage,games) for key,a,x,p in choices if key==k]
        if rows:
            a,x,p,r=map(np.asarray,zip(*rows))
            assert np.allclose(logits(w,x,k)[1],p,atol=1e-9)
            groups[k]=(a,x,p,r)
    for epoch in range(4):
        gradients={k:np.zeros_like(y) for k,y in w.items()}
        for k,(a,x,old,r) in groups.items():
            h,p=logits(w,x,k)
            q=np.arange(len(a));ratio=p[q,a]/old[q,a]
            mask=np.where(r>0,ratio<=1.2,ratio>=.8)
            dz=(mask*r*ratio)[:,None]*(np.eye(3)[a]-p)/math.sqrt(len(a))
            dh=(dz@w[k])*(1-h*h)
            gradients[k]=dz.T@h;gradients[k+'Bias']=dz.sum(0)
            gradients['w']+=dh.T@x;gradients['b']+=dh.sum(0)
        out['step']+=1
        t=out['step']
        norm=max(1,math.sqrt(sum(float((g*g).sum()) for g in gradients.values())))
        for k,g in gradients.items():
            if k not in ('w','b') and k.removesuffix('Bias') not in groups:continue
            g=g/norm
            m[k]=.9*m[k]+.1*g;v[k]=.999*v[k]+.001*g*g
            w[k]=w[k]+.004*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
            assert np.isfinite(w[k]).all()
    for k in ('w','b'):out['extra'][k]=w[k].tolist()
    for k in PERIOD:
        out['extra']['out'][k]=w[k].tolist();out['extra']['c'][k]=w[k+'Bias'].tolist()
    out['m']={k:y.tolist() for k,y in m.items()};out['v']={k:y.tolist() for k,y in v.items()}
    report={k:dict(receipts=len(a),meanChange=float(np.mean(abs(logits(w,x,k)[1]-p)))) for k,(a,x,p,_) in groups.items()}
    return out,dict(games=[r['idx'] for r,_,_ in games],timingChange=delta,heads=report)

def verify_sequence(net,idx,seq):
    assert seq
    p=prob(net,np.array([a[2] for a in seq]),np.array([a[1] for a in seq]))[2]
    rng=seed_for(idx);last=-10000;phase=0;waves=0
    for (t,side,x,ch,u,flip,action,released,wave),expected in zip(seq,p):
        rng=rng*16807%2147483647
        assert len(x)==net['w'].shape[1] and t>=last+10000 and side==phase and abs(ch-expected)<1e-8
        assert abs(u-rng/2147483647)<1e-10 and flip==int(u<ch)
        assert action==(('hold','attack'),('continue','withdraw'))[side][flip]
        phase^=flip;waves+=int(action=='attack')
        assert released==phase and wave==waves
        last=t
