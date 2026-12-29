"""Fit on games 1-8 only, then evaluate read-only against unmodified BFC."""
from field_trial import *
DATA=FIELD/'memory'
def fit(rows):
    A={k:np.eye(N) for k in KEYS}
    b={k:np.zeros(N) for k in KEYS}
    for row in rows:
        assert 1<=row['game']<=8 and row['training']
        # Discount real subsequent payoffs and the terminal outcome. No reward
        # for choosing a stance or putting up a specific structure.
        g=float(row['outcome'])
        for d in reversed(row['actions']):
            if d['reward'] is not None:g=.30*d['reward']+.70*g
            x=np.array(d['x'])
            for a in [d['stance'],d['invest']]:
                A[a]+=np.outer(x,x)
                b[a]+=x*g
    return {k:dict(inv=np.linalg.inv(A[k]).tolist(),b=b[k].tolist()) for k in KEYS}

def get_cfg(bot):
    with zipfile.ZipFile(bot) as z:
        js=z.read('multiplay/skirmish/rbot3.js').decode()
    return json.loads(js.split('const FC=',1)[1].split(';\n',1)[0])

def audit_choices(row,bot):
    n=row['idx']
    p=Path(row['job'])/'rbot3.0.log'
    cfg=get_cfg(bot)
    training=cfg['training']
    assert training==(n<=8)
    choices=load_frames(p,'CHOICE');rewards=load_frames(p,'PAYOFF')
    assert len(choices)>1 and len(rewards)==len(choices)-1
    assert all(c[0]-a[0]==cfg['interval']==b[0]-a[0] for a,b,c in zip(choices,rewards,choices[1:]))
    posted=load_frames(p,'SITE');finished=load_frames(p,'FORT')
    tech=load_frames(p,'DEVELOP')
    P={k:np.array(m['inv']) for k,m in cfg['model'].items()}
    b={k:np.array(m['b']) for k,m in cfg['model'].items()}
    actions=[]
    for i,(t,context,stance,purchase,walls,guns,order,study) in enumerate(choices):
        x=np.array(context,float)
        assert x.shape==(N,) and np.all(np.isfinite(x))
        for selected,options in [stance,purchase]:
            assert selected in [o[0] for o in options]
            for k,mean,unc,score in options:
                proj=P[k]@x
                calculated=proj@b[k]; sd=np.sqrt(max(0,proj@x))
                assert np.allclose([calculated,sd,calculated+(cfg['exploration']*sd if training else 0)],[mean,unc,score])
            if not training:assert selected==max(options,key=lambda o:o[3])[0]
        r=rewards[i][1] if i<len(rewards) else None
        actions.append(dict(ms=t,stance=stance[0],invest=purchase[0],x=context,reward=r))
        if training and r is not None:
            for k in [stance[0],purchase[0]]:
                u=P[k]@x
                P[k]-=np.outer(u,u)/(1+u@x)
                b[k]+=x*r
    with zipfile.ZipFile(MP) as z: keys=sorted(json.loads(z.read('stats/structure.json')))
    packets_built=[]
    for t,k,v in packets(1,[row]):
        if k!=112 or v[0]!=0 or v[1]==2 or v[2]!=4:continue
        _,j=readNum(v,3);_,j=readNum(v,j)
        ref,_=readNum(v,j)
        stat=ref-0x0d0000
        if 0<=stat<len(keys):packets_built.append((t,keys[stat]))
    req={(q[2],q[3],q[4]) for q in posted if q[5]}
    assert all((s[4],s[2],s[3]) in req for s in finished)
    assert len(set(s[1] for s in finished))==len(finished)
    packets_by_key=Counter(k for t,k in packets_built)
    assert not (Counter(s[4] for s in finished)-packets_by_key)
    rec=dict(game=n,training=training,outcome=row['outcome'],actions=actions,choices=dict(Counter(a['stance'] for a in actions)),
             investment=dict(Counter(a['invest'] for a in actions)),fortifications=dict(Counter(s[5] for s in finished)),
             siteOrders=posted,completed=finished,development=tech,packetsByKey=dict(packets_by_key),replay=row['replay'])
    print('Decisions',n,rec['choices'],rec['investment'],'finished',rec['fortifications'],flush=True)
    save(FIELD/f'game{n:02d}'/'choices.json',rec)
    return rec

def play_trial():
    baseline()
    DATA.mkdir(exist_ok=True)
    old=[]
    for tag,indices in [('opening',[1]),('second',[2,3,4]),('third',[5,6,7,8]),('evaluation',[9,10])]:
        training=indices[0]<=8
        model=fit(old)
        bot=make(tag,model,training)
        # Reuse the exact same candidate in the last two matches. Keep their
        # observations and results in separate game folders, outside DATA.
        frozen={p.name:sha(p) for p in DATA.iterdir()}
        if not training:
            assert [v['game'] for v in old]==list(range(1,9))
            assert get_cfg(bot)['model']==read(DATA/'third.json')['model']
            save(FIELD/'lock.json',dict(training=frozen,candidate=sha(bot)))
        def play(n):
            r=game(FIELD,n,bot,'original')
            checks(r,bot,FIELD)
            return audit_choices(r,bot)
        futures=[]
        with cf.ThreadPoolExecutor(max_workers=len(indices)) as pool:
            for n in indices:
                if futures and not (FIELD/f'game{n:02d}'/'native.json').exists():time.sleep(4)
                futures.append(pool.submit(play,n))
            batch=[f.result() for f in futures]
        if training:
            old+=batch
            save(DATA/(tag+'.json'),dict(model=fit(old),games=[r['game'] for r in old],replays=[r['replay'] for r in old]))
            assert model!=fit(old)
            print('Updated from',len(old),'training games',flush=True)
        else:
            assert {p.name:sha(p) for p in DATA.iterdir()}==frozen
            assert sha(bot)==read(FIELD/'lock.json')['candidate']
            assert len(set(r['replay'] for r in old+batch))==10
            baseline()
            print('Frozen evaluation', [r['outcome'] for r in batch])
if __name__=='__main__':play_trial()