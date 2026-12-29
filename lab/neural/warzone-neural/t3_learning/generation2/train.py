"""Learning only accepts native rows under the training tree. Evaluation has a separate reader."""
from learn import *
TRAIN=RUN/'training'
def frames_for(row,entrypoint='rbot3.js'):
    path=Path(row['job'])
    assert sha(path/'match.wzrp')==row['replay'] and sha(path/'bot.wz')==row['bot']
    assert entrypoint in ('rbot3.js','t4.js')
    f=load_frames(path/(Path(entrypoint).stem+'.0.log'),'T4' if entrypoint=='t4.js' else 'T3')
    assert len(f)>15 and all(y[0]-x[0]==500 for x,y in zip(f,f[1:])), 'bad T3 clock'
    assert len(f[0][1])==56 and f[0][4][:4]==[4,4,66,66], f[0][4]
    assert f[-1][0]>=row['seconds']*1000-1500, 'truncated T3 log'
    assert all(np.isfinite(x[1]).all() for x in f)
    return f
def audit(row,entrypoint='rbot3.js'):
    f=frames_for(row,entrypoint)
    commands=sum((Counter(s[7]) for s in f),Counter())
    produced=sum((Counter(s[8]) for s in f),Counter())
    assert sum(commands.values())>0 and sum(produced.values())>0 and row['topics']>0
    assert row['built']>0
    counts=Counter(s[3][0] for s in f)
    return dict(ticks=len(f),step_ms=500,commands=dict(commands),templates=dict(produced),rejected=sum(t[10] for t in f),
                target_changes=sum(a[6]!=b[6] for a,b in zip(f,f[1:])),overrides=sum(t[11] for t in f),
                high=dict(Counter(s[2][0] for s in f if s[2])),low=dict(counts),
                positions_seen=sum(bool(t[6]) for t in f),max_progress=max(t[4][4] for t in f))
def estimate_rewards(f,row,phase):
    # Differences are net changes (including reinforcements) and are not counted as kills.
    v=np.array([s[4] for s in f])
    diff=np.diff(v,axis=0,append=v[-1:])
    combat=np.clip((diff[:,5]-diff[:,6])/35,-.3,.3)
    objectives=(diff[:,8]-diff[:,7])/35
    r=.14*combat + .16*diff[:,4] + .16*objectives
    exchange=(row['kills']-row['lost'])/(row['kills']+row['lost']+10)
    damage=(row['structures']-row['structures_lost'])/(row['structures']+row['structures_lost']+5)
    if phase=='combat':
        # During the introductory combat task only train on troop exchanges and engagement.
        r=.28*combat+.06*diff[:,4]
        r[-1]+=.75*exchange+.25*row['outcome']
    elif phase=='combined':
        r[-1]+=.72*row['outcome']+.12*exchange+.16*damage
    else:
        r*=.5
        r[-1]+=row['outcome']+.06*exchange+.09*damage
    return r

def experience(f,row,phase,key):
    if phase=='combat' and key=='high':return None
    r=estimate_rewards(f,row,phase)
    ids=[];X=[];P=[];A=[];scores=[]
    for i,t in enumerate(f):
        if key=='high':
            if not t[2]:continue
            decision=t[2];x=t[1]
        else:
            # At t+1 the action counters describe commands from interval t.
            if i+1>=len(f) or not t[5] or not f[i+1][7]:continue
            if not any(k in f[i+1][7] for k in ('2','31','14','13')):continue
            decision=t[3];x=t[1]+np.eye(3)[t[12]].tolist()
        a,p,q=decision
        ids.append(i);X.append(x);P.append(p);A.append(a);scores.append(q)
    if not ids:return None
    # Time-aware Monte Carlo returns, including the gaps between actual decision opportunities.
    gamma=.99975 if key=='high' else .996
    returns=np.zeros(len(r));g=0
    for j in range(len(r)-1,-1,-1):
        g=r[j]+gamma*g;returns[j]=g
    return dict(x=np.array(X),p=np.array(P),a=np.array(A),q=np.array(scores),ret=returns[ids],tick=np.array(ids),
                game=np.full(len(ids),row['idx']))
def teacher_labels(row):
    f=load_frames(Path(row['job'])/'opponent.1.log','TEACH')
    assert len(f)>15 and all(y[0]-x[0]==600 for x,y in zip(f,f[1:])), 'teacher cadence'
    by=defaultdict(Counter)
    for t,nxt in zip(f,f[1:]):
        for name,value in nxt[8].items():by[t[0]//30000][purpose(name)]+=value
    examples={'high':[],'low':[]};times=set()
    for t,nxt in zip(f,f[1:]):
        bucket=t[0]//30000
        if not by[bucket]:continue
        a=by[bucket].most_common(1)[0][0]
        if bucket not in times:examples['high'].append((t[1],a));times.add(bucket)
        label=posture(Counter({int(k):v for k,v in nxt[7].items()}))
        if label is not None:examples['low'].append((t[1]+np.eye(3)[a].tolist(),label))
    return examples,len(f)

def joined(traces):
    return {k:np.concatenate([t[k] for t in traces]) for k in traces[0]}
def update_actor(net,batch,memory):
    x,p,a,ret=(batch[k] for k in ('x','p','a','ret'))
    h,prob,qs=forward(net,x)
    assert np.allclose(prob,p,atol=1e-6) and np.allclose(qs,batch['q'],atol=1e-6),'policy mismatch'
    baseline=(qs*p).sum(axis=1)
    advantage=(ret-baseline)
    scale=max(.08,np.std(advantage))
    adv=np.clip(advantage/scale,-2.,2.)
    step(net,x,a,.06,adv,ret)
    # Refit the value heads to chosen actions only. Prior generations influence
    # this critic, while the policy gradient is computed only from on-policy data.
    train=joined(memory)
    for _ in range(18):
        step(net,train['x'],train['a'],.08,np.zeros(len(train['a'])),train['ret'])
    return dict(decisions=len(a),available=len(train['a']),meanReturn=float(ret.mean()),
                actorChange=float(abs(forward(net,x)[1]-p).mean()))
def contrast(net,trace,prior,key):
    # Test-only estimates for unchosen options. Scores are based only on preceding
    # training games. Skip comparisons without examples of every action.
    if not prior:return []
    history=joined(prior)
    support=np.bincount(history['a'],minlength=3)
    if min(support)<2:return []
    x=trace['x'];pred=forward(net,x)[2]
    records=[]
    for j in range(0,len(x),max(1,len(x)//30)):
        observed=int(trace['a'][j])
        alt=max((k for k in range(3) if k!=observed),key=lambda k:pred[j,k])
        records.append(dict(head=key,match=int(trace['game'][j]),tick=int(trace['tick'][j]),
            chosen=ACTIONS[key][observed],other=ACTIONS[key][alt],predicted=list(pred[j]),
            estimatedDelta=float(pred[j,alt]-pred[j,observed]),observedReturn=float(trace['ret'][j]),
            priorActionCounts=support.tolist()))
    return records

def train_batch(src,out,phase,indices):
    assert src.parent==TRAIN and out.parent==TRAIN and set(indices)<=set(range(1,9))
    assert not out.exists()
    model=read(src)
    nets={k:as_model(m) for k,m in model.items()}
    records=[];examples={'low':[],'high':[]};obs={'low':[],'high':[]};diffs=[]
    earlier=read(TRAIN/'memory.json') if (TRAIN/'memory.json').exists() else []
    assert not set(indices)&{r['idx'] for r in earlier}
    for i in indices:
        slot=TRAIN/f'game{i:02d}'
        row=read(slot/'native.json')
        assert row['idx']==i and row['opponent']!='original' and row['replay'] not in {q['replay'] for q in earlier+records}
        f=frames_for(row)
        row['stage']=phase
        row['audit']=audit(row)
        if row['opponent']=='teacher':
            labels,n=teacher_labels(row)
            row['teacherTicks']=n
            # The instrumented opponent may demonstrate a useful response even
            # when it fails, but only wins are used for behaviour cloning.
            if row['outcome']==-1:
                for k in examples:examples[k].extend(labels[k])
        for k in nets:
            d=experience(f,row,phase,k)
            if d:
                obs[k].append(d)
                np.savez_compressed(slot/(k+'.npz'),**d)
        records.append(row)
    report=dict(parent=sha(src),ids=indices)
    for k,net in nets.items():
        prior=[]
        for row in earlier:
            p=TRAIN/f"game{row['idx']:02d}"/(k+'.npz')
            if p.is_file():
                with np.load(p) as buf:prior.append(dict(buf))
        if not obs[k]:continue
        for d in obs[k]:diffs.extend(contrast(net,d,prior,k))
        batch=joined(obs[k])
        report[k]=update_actor(net,batch,prior+obs[k])
        if examples[k]:
            x,a=zip(*examples[k])
            report[k]['teacher']=imitate(net,x,a,3,.025)
    assert 'low' in report and ('high' in report or phase=='combat')
    report['counterfactuals']=len(diffs)
    save(out.with_suffix('.estimates.json'),diffs)
    save(out,{k:{i:a.tolist() for i,a in v.items()} for k,v in nets.items()})
    assert sha(out)!=sha(src)
    report['checkpoint']=sha(out)
    save(out.with_suffix('.update.json'),report)
    save(TRAIN/'memory.json',earlier+records)
    print('Learned',phase,report,flush=True)
