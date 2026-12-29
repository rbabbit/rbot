"""Applied choices and observed outcomes for combined PPO. No model or file I/O."""
import math
import json
import torch

def masks(rows,endings):
    result=[0]*len(rows)
    start=0
    for last in sorted(endings):
        part=rows[start:last+1]
        modern='feedback' in part[0]['frame']
        for i,r in enumerate(part):
            f=r['frame']
            if modern:
                prev=f['feedback']
                if prev['v']!=2 or prev['seq']!=i or f['seq']!=i+1:
                    raise ValueError('Misaligned feedback')
                immediate=r['used']
                if type(immediate)!=int or not 0<=immediate<65536:
                    raise ValueError('Invalid movement mask')
                result[start+i]|=immediate
                if i:
                    mask=prev['mask']
                    origin=prev['plan']-1
                    if (type(mask)!=int or not 0<=mask<65536 or not 0<=origin<i or
                        mask & part[i-1]['used'] != part[i-1]['used']):
                        raise ValueError('Invalid delayed credit')
                    research=(1<<3)|(1<<7)
                    result[start+i-1]|=mask & ~research
                    result[start+origin]|=mask & research
            else:
                # Legacy MP traces only confirm movement. Do not guess economy usage.
                if not r.get('accepted'):continue
                roles=r['roles']
                if roles['scout']:result[start+i]|=1<<12
                if roles['retreat']:result[start+i]|=1<<14
                if roles['main']+roles['defend']+roles['retreat']:result[start+i]|=1<<15
                route=i-i%3
                origin=part[route]
                if roles['main']:
                    result[start+route]|=1
                    if origin['target']==origin['actual']:
                        result[start+route]|=2
                        if origin['action'][1] in (1,2):result[start+route]|=4
                if roles['defend']:
                    if origin['action'][1]==3:result[start+route]|=2
                    else:result[start+i]|=1<<13
        # After all delayed masks have arrived, move only lane, objective and
        # order credit back to the sample which actually determined this route.
        for i,r in enumerate(part):
            seq=r.get('routeSeq',i+1)
            if type(seq)!=int or not max(1,i-4)<=seq<=i+1:
                raise ValueError('Invalid route credit')
            if seq!=i+1:
                if part[seq-1].get('routeSeq')!=seq or part[i-1].get('routeSeq')!=seq:
                    raise ValueError('Broken route sequence')
                result[start+seq-1]|=result[start+i]&7
                result[start+i]&=~7
        start=last+1
    if start!=len(rows) or not any(result):raise ValueError('No credited decisions')
    return torch.tensor([[bool(m & (1<<h)) for h in range(16)] for m in result])

def native_score(job,result):
    """Cross-check the final Warzone report against the runner, including old replays."""
    raw=(job/'engine.log').read_text(errors='replace')
    marker='__REPORTextended__'
    if marker not in raw or not result.get('complete'):
        raise ValueError('Missing native final score')
    report=json.JSONDecoder().raw_decode(raw.rsplit(marker,1)[1])[0]
    players=report['playerData'][:2]
    if report['gameTime']//1000!=result['seconds'] or len(players)!=2:
        raise ValueError('Native result mismatch')
    for i,player in enumerate(players):
        saved=result['players'][i]
        # The game log can be flushed between declaring the loser and marking
        # the survivor as winner. Accept only that one-way finalisation.
        finalized=(saved['usertype']=='contender' and player['usertype']=='winner'
                   and result['players'][1-i]['usertype']==players[1-i]['usertype']=='loser')
        if (player['position']!=i or (not finalized and saved['usertype']!=player['usertype'])
                or any(saved[k]!=player[k] for k in ('position','kills','droidsLost','droidsBuilt','droids'))
                or any(saved[k]!=player[k] for k in ('structuresLost','structureKills') if k in saved)):
            raise ValueError('Native result mismatch')
    return {k:players[0][k] for k in ('kills','droidsLost','structureKills','structuresLost')}

def rewards(rows,endings,scores=None):
    # A destruction event includes recycling. Only use native kill/loss counters
    # once at the end. Remote games without verified counters get no combat bonus.
    if scores is None:scores={}
    if not scores.keys()<=endings.keys():raise ValueError('Score outside game boundary')
    peak=budget=0.
    for i,row in enumerate(rows):
        if i in endings:
            terms=dict(combat=0.,buildings=0.,home=0.)
            if i in scores:
                s=scores[i]
                for k in ('kills','droidsLost','structureKills','structuresLost'):
                    if type(s.get(k))!=int or s[k]<0:raise ValueError('Bad native score')
                terms.update(combat=.001*(s['kills']-s['droidsLost']),
                             buildings=.008*s['structureKills'],home=-.002*s['structuresLost'])
            value=max(-.5,min(.5,budget+sum(terms.values())))
            row.update(reward=endings[i]+value-budget,signals=terms)
            peak=budget=0.
            continue
        f,g=row['frame'],rows[i+1]['frame']
        # Two consecutive observations with a group across a line. Only pay
        # once for each new high-water mark during the match.
        def depth(index,minimum,full):
            n=min(round(frame['extra'][index]*frame['units']) for frame in (f,g))
            return min(1.,n/full) if n>=minimum else 0.
        advance=.04*depth(4,4,20)+.12*depth(11,3,12)
        gain=max(0.,advance-peak)
        peak=max(peak,advance)
        escaped=g.get('feedback',{}).get('escaped',0)-f.get('feedback',{}).get('escaped',0)
        if type(escaped)!=int or not 0<=escaped<=2000:raise ValueError('Invalid event count')
        terms=dict(advance=gain,escape=.001*escaped)
        value=min(.20,budget+sum(terms.values()))
        row.update(reward=value-budget,signals=terms)
        budget=value

def optimise(model,x,actions,mask):
    """Clipped PPO over the subset of categorical outputs used by the controller."""
    buf=model.rollout_buffer
    policy=model.policy
    policy.set_training_mode(True)
    opt=policy.optimizer
    for group in opt.param_groups:group['lr']=model.lr_schedule(1.)
    eps=model.clip_range(1.)
    # Learn a state-dependent correction in normalized latent coordinates.
    # It starts at exactly zero. Fold it into the standard exportable actor below.
    with torch.no_grad():
        features=policy.mlp_extractor.forward_actor(policy.extract_features(x[mask.any(1)]))
        center=features.mean(0)
        scale=features.std(0,unbiased=False).clamp_min(.1)
    head=policy.action_net
    delta=torch.nn.Linear(head.in_features,head.out_features)
    torch.nn.init.zeros_(delta.weight)
    torch.nn.init.zeros_(delta.bias)
    adjust=torch.optim.Adam(delta.parameters(),lr=model.lr_schedule(1.))
    def distribution(idx):
        pi,vf=policy.mlp_extractor(policy.extract_features(x[idx]))
        logits=torch.nn.functional.linear(pi,head.weight.detach(),head.bias.detach())+delta((pi-center)/scale)
        dist=policy.action_dist.proba_distribution(logits).distribution
        lp=torch.stack([d.log_prob(a) for d,a in zip(dist,actions[idx].T)],1)
        entropy=torch.stack([d.entropy() for d in dist],1)
        return (lp*mask[idx]).sum(1),(entropy*mask[idx]).sum(1),policy.value_net(vf).flatten()
    with torch.no_grad():old=distribution(slice(None))[0]
    advantage=torch.as_tensor(buf.advantages.flatten())
    returns=torch.as_tensor(buf.returns.flatten())
    used=mask.any(1)
    if used.sum()>1:
        a=advantage[used]
        advantage=(advantage-a.mean())/(a.std()+1e-8)
    for _ in range(model.n_epochs):
        for idx in torch.randperm(len(x)).split(model.batch_size):
            lp,entropy,values=distribution(idx)
            ratio=(lp-old[idx]).exp()
            a=advantage[idx]
            gain=torch.minimum(ratio*a,ratio.clamp(1-eps,1+eps)*a)+model.ent_coef*entropy
            loss=-(gain*used[idx]).sum()/used[idx].sum().clamp_min(1)+model.vf_coef*(returns[idx]-values).square().mean()
            if not torch.isfinite(loss):raise ValueError('Invalid PPO loss')
            opt.zero_grad(set_to_none=True)
            adjust.zero_grad()
            loss.backward()
            # Do not apply stale Adam momentum to heads with no choices in a batch.
            inactive=~torch.repeat_interleave(mask[idx].any(0),torch.tensor(model.action_space.nvec))
            for p in delta.parameters():
                for key in ('exp_avg','exp_avg_sq'):
                    if key in adjust.state[p]:adjust.state[p][key][inactive]=0
            torch.nn.utils.clip_grad_norm_([*policy.parameters(),*delta.parameters()],model.max_grad_norm)
            opt.step()
            adjust.step()
        model._n_updates+=1
    with torch.no_grad():
        weight=delta.weight/scale
        head.weight.add_(weight)
        head.bias.add_(delta.bias-weight@center)
