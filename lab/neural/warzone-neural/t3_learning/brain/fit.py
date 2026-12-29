"""Predict trajectories from a player observation and a candidate action."""
from data import HERE,ROOT,BASE,ar,np,save,HORIZON,extract
import torch,sys,json,zipfile,collections
from torch import nn
ARCH=ROOT/'archive'
def clusters(rows,num=9):
    p=np.array([r[3] for r in rows if r[2]=='plan'])
    rng=np.random.default_rng(183)
    c=[p.mean(0)]
    while len(c)<num:
        d=((p[:,None]-c)**2).sum(-1).min(1)
        c.append(p[rng.choice(len(p),p=d/d.sum())])
    for _ in range(35):
        g=((p[:,None]-c)**2).sum(-1).argmin(1)
        c=[p[g==i].mean(0) if (g==i).any() else c[i] for i in range(num)]
    return np.array(c)

def f32(v):return torch.as_tensor(np.asarray(v),dtype=torch.float32)
def plain(x):return x.detach().numpy().tolist()
def fit(rows,h,held,catalog,plans,prior=None,records=None,new_jobs=()):
    sub=[r for r in rows if r[2]==h]
    if h=='plan':
        a=np.array([r[3] for r in sub])
        ids=((a[:,None]-plans)**2).sum(-1).argmin(1)
        desc=plans
    else:
        options=list(catalog['action'][h])
        ids=np.array([options.index(r[3]) for r in sub])
        desc=np.array(list(catalog['action'][h].values()))
    tr=np.array([r[0] not in held for r in sub])
    x=f32([r[4] for r in sub])
    y=f32([r[5] for r in sub])
    # Include identifier alongside transferable stats. No coefficient for unseen IDs.
    count=np.bincount(ids[tr],minlength=len(desc))
    tag=np.diag(np.minimum(count/12,1))
    feat=f32(np.column_stack([desc,tag]))
    mean=x[tr].mean(0);scale=x[tr].std(0).clamp(min=.075)
    center=y[tr].mean(0);units=y[tr].std(0).clamp(min=1.)
    if prior:
        mean,scale,center,units=map(f32,[prior[k] for k in ['mean','scale','center','units']])
    v=torch.cat([((x-mean)/scale).clamp(-4,4),feat[ids]],1)
    target=(y-center)/units
    net=nn.Sequential(nn.Linear(v.size(1),40),nn.Tanh(),nn.Linear(40,3))
    if prior:
        net.load_state_dict({k:f32(u) for k,u in prior['net'].items()})
    opt=torch.optim.AdamW(net.parameters(),lr=.0008 if prior else .005,weight_decay=.03)
    train=torch.from_numpy(np.flatnonzero(tr))
    if prior:
        new=torch.from_numpy(np.array([i for i,r in enumerate(sub) if r[0] in new_jobs],dtype=np.int64))
        train=torch.cat([train,new.repeat(5)])
    for _ in range(3 if prior else 22):
        for batch in train[torch.randperm(len(train))].split(192):
            err=net(v[batch])-target[batch]
            loss=err.square().mean()
            opt.zero_grad();loss.backward();opt.step()
    with torch.no_grad():
        pred=net(v[~tr])*units+center
        error=lambda p:plain(((p-y[~tr])**2).mean(0).sqrt())
        metrics=dict(train=int(tr.sum()),validation=int((~tr).sum()),rmse=error(pred),mean_rmse=error(center))
    # Pre-project action terms once so the JS VM only runs the small state encoder once per tick.
    w=net[0].weight
    model=dict(mean=plain(mean),scale=plain(scale),center=plain(center),units=plain(units),
               net={k:plain(a) for k,a in net.state_dict().items()})
    live=dict(mean=plain(mean),scale=plain(scale),center=plain(center),units=plain(units),
              encoder=plain(w[:,:x.size(1)]),bias=plain(net[0].bias),out=plain(net[2].weight),offset=plain(net[2].bias),
              proj=plain(feat@w[:,x.size(1):].T),counts=count.tolist())
    if records:
        from experience import distill
        live['experience']=distill(sub,ids,tr,v,len(desc),records)
    return model,live,metrics

def build(label,previous=None):
    ar.check()
    torch.manual_seed(821)
    dest=ROOT/label
    dest.mkdir(exist_ok=True)
    assert not (dest/'bot.wz').exists(), 'use a fresh label, packaged versions are immutable'
    m=ar.read(BASE)
    c=ar.read(ARCH/'jobs.json')['catalog']
    proof=ar.read(ARCH/'evidence.json')
    assert proof['base']==ar.sha(BASE)
    rows=ar.read(ARCH/'samples.json')
    prev=None
    history=[]
    new_jobs=set()
    if previous:
        source=ROOT/previous
        prev=ar.read(source/'checkpoint.json')
        feedback=ar.rows(previous)
        assert feedback and not list(source.glob('running-*.json'))
        assert all(r['package']==ar.sha(source/'bot.wz') for r in feedback)
        history=ar.read(source/'history.json') if (source/'history.json').is_file() else []
        for old in dict.fromkeys(item['destination'] for item in history):
            rows+=ar.read(ROOT/old/'samples.json')
        assert set(prev['games'])=={r[0] for r in rows}-set(proof['holdout'])
        new_jobs={r['job'] for r in feedback}
        assert len(new_jobs)==len(feedback) and new_jobs.isdisjoint({r[0] for r in rows})
        consumed={r['replay'] for r in proof['matches']}|{p['match']['replay'] for p in history}
        from pathlib import Path
        for r in feedback:
            assert r['replay'] not in consumed and r['replay']==ar.sha(Path(r['job'])/'match.wzrp')
            consumed.add(r['replay'])
            history.append(dict(destination=label,match=r))
        rows+=extract(feedback,c,m['heads']['order'],dest)
        save(dest/'history.json',history)
    held=set(proof['holdout'])
    plans=np.array(prev['plans']) if prev else clusters([r for r in rows if r[0] not in held])
    brain=dict(plans=plans.tolist(),catalog={k:v for k,v in c.items() if k!='action'},horizon=HORIZON)
    checkpoint=dict(plans=plans.tolist(),games=sorted(set(r[0] for r in rows)-held),heads={})
    metrics={}
    records=proof['matches']+[item['match'] for item in history] if prev else None
    for h in HORIZON:
        prior=prev['heads'][h] if prev else None
        checkpoint['heads'][h],brain[h],metrics[h]=fit(rows,h,held,c,plans,prior,records,new_jobs)
    save(dest/'checkpoint.json',checkpoint)
    save(dest/'metrics.json',metrics)
    m['brain']=brain
    save(dest/'model.json',m)
    raw=(dest/'model.json').read_text()
    policy='policy.js' if previous else 'initial.js'
    js='const T3='+raw+';'+'\n'+'\n'.join((HERE/f).read_text(encoding='utf8') for f in ['perception.js',policy,'native.js'])
    with zipfile.ZipFile(dest/'bot.wz','x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('multiplay/skirmish/rbot3.js',js)
        z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'t3-bot Brain','js':'rbot3.js'}}))
    print(label,len(checkpoint['games']),metrics,flush=True)
if __name__=='__main__':build(*sys.argv[1:])