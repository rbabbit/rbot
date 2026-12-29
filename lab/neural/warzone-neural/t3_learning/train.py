"""One bounded outcome-based update per batch. Recomputes the masked likelihoods on CPU."""
from model import OUT, Net, sha
from pathlib import Path
import torch, collections, json, sys
import train_external as base
import credit

def read_episode(path,record,inputs):
    row=json.loads(record.read_text())
    job=Path(row['job'])
    if not (row['package']==sha(path/'t3-learn.wz')==sha(job/'bot.wz')
            and sha(path/'model.json')==row['model'] and (job/'match.wzrp').stat().st_size>100):
        raise ValueError('Stale or incomplete episode')
    result=json.loads((job/'outcome.json').read_text())
    score=credit.native_score(job,result)
    terminal=base.terminal_reward(result)
    assert row['outcome']==terminal and row['score']==score
    # No bonuses for scripted tactics. Combat counts only break ties between outcomes.
    def balance(a,b):
        return (a-b)/(a+b+1)
    reward=terminal+.2*balance(score['kills'],score['droidsLost'])+.2*balance(score['structureKills'],score['structuresLost'])
    counts=collections.Counter()
    samples=collections.defaultdict(list)
    previous={}
    state=None
    timestamp=-1
    fired=set()
    with (job/'rbot3.0.log').open() as src:
        for line in src:
            tag,_,raw=line.partition('@')
            if tag not in ('FRAME','UNIT','SITE','TECH','T3'):continue
            a=json.loads(raw)
            if tag=='FRAME':
                assert timestamp<a[0]
                timestamp,state,visible=a
                counts['ticks']+=1
                continue
            if tag!='T3':
                counts[tag]+=1
                continue
            local,actions,uid,accepted,info=a
            assert state and len(state+local)==inputs
            op=info[0]
            if op=='attack' and info[5] not in visible:raise ValueError('Invisible target')
            if op in ('keep','move','scout','stop','rtr','attack'):
                if uid in previous:
                    last=previous[uid]
                    if last[0] in ('move','scout') and info[1:3]!=last[1:3]:
                        counts['moved_after_order']+=1
                    if last[0]=='attack' and info[7]>last[7]:
                        counts['fired_after_attack']+=1
                        fired.add(uid)
                previous[uid]=info
            counts[op if accepted else 'rejected_'+op]+=1
            # Rejected calls are measured separately. They provide no evidence of execution.
            for h,i,legal,lp,features in actions:
                samples[h].append((state+local,i,legal,lp,features,accepted))
    counts['distinct_shooters_after_attack']=len(fired)
    if not counts['ticks'] or not samples:raise ValueError('No decisions')
    return samples,dict(row,reward=reward,counts=dict(counts))

def batch(h,samples,net):
    states,labels,legal,old,features,accepted=zip(*samples)
    x=torch.tensor(states,dtype=torch.float32)
    i=torch.tensor(labels)
    if h=='target':
        rows=[torch.tensor(f,dtype=torch.float32) for f in features]
        pads=torch.nn.utils.rnn.pad_sequence(rows,batch_first=True)
        mask=torch.arange(pads.size(1))[None,:]<torch.tensor([len(r) for r in rows])[:,None]
    else:
        pads=None
        mask=torch.ones(len(samples),len(net.spec['heads'][h]),dtype=torch.bool)
        for j,options in enumerate(legal):
            if options is not None:
                if len(set(options))!=len(options) or min(options)<0:raise ValueError('Invalid mask')
                mask[j]=False
                mask[j,options]=True
    assert mask.gather(1,i[:,None]).all()
    return x,i,mask,torch.tensor(old),pads,torch.tensor(accepted,dtype=torch.bool)

def likelihood(net,h,b):
    x,i,mask,old,pads,valid=b
    logits=net(x,h)
    if pads is not None: logits=(pads*logits.unsqueeze(1)).sum(-1)
    logits=logits.masked_fill(~mask,-torch.inf)
    lp=logits.log_softmax(-1).gather(1,i[:,None]).flatten()
    return lp,logits.argmax(-1)

def load(path,net):
    batchlist=[]
    records=[]
    for record in sorted(path.glob('external-*.json')):
        samples,row=read_episode(path,record,net.encoder.in_features)
        if any(r['job']==row['job'] for r in records):raise ValueError('Duplicate episode')
        batches={h:batch(h,s,net) for h,s in samples.items()}
        with torch.no_grad():
            err=max((likelihood(net,h,b)[0]-b[3]).abs().max().item() for h,b in batches.items())
        if not err<.0001:raise ValueError('Engine likelihood mismatch '+str(err))
        row.update(max_logp_error=err,samples={k:len(s) for k,s in samples.items()})
        records.append(row)
        batchlist.append(batches)
        print(Path(row['job']).name,row['outcome'],row['score'],round(err,7),row['counts'],flush=True)
    if not records:raise ValueError('No complete games')
    return batchlist,records

def train(version,dest=None):
    path=OUT/version
    net=Net.load(path)
    games,records=load(path,net)
    (path/'verified.json').write_text(json.dumps(records,indent=2))
    if not dest:return
    rewards=torch.tensor([r['reward'] for r in records])
    if len(games)<2 or rewards.std()<1e-6:raise ValueError('Not enough independent outcome signal')
    advantage=(rewards-rewards.mean())/rewards.std()
    opt=torch.optim.Adam(net.parameters(),lr=.002)
    with torch.no_grad():
        old=[{h:likelihood(net,h,b)[1] for h,b in game.items()} for game in games]
    for _ in range(3):
        opt.zero_grad()
        for game,adv in zip(games,advantage):
            losses=[]
            for h,b in game.items():
                lp,_=likelihood(net,h,b)
                valid=b[-1]
                if not valid.any():continue
                ratio=(lp[valid]-b[3][valid]).exp()
                losses.append(-torch.minimum(adv*ratio,adv*ratio.clamp(.85,1.15)).mean())
            (torch.stack(losses).mean()/len(games)).backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
        opt.step()
    changes=collections.Counter()
    with torch.no_grad():
        for game,before in zip(games,old):
            for h,b in game.items():
                changes[h]+=int(((likelihood(net,h,b)[1]!=before[h])&b[-1]).sum())
    target=OUT/dest
    net.save(target)
    (target/'update.json').write_text(json.dumps(dict(parent=version,episodes=records,
        advantages=advantage.tolist(),changed_preferences=dict(changes)),indent=2))
    print('Changed preferences on accepted decisions',changes)

if __name__=='__main__':
    train(*sys.argv[1:])
