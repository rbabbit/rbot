"""Learn relative target preferences, contact responses and designs from real orders."""
from model import OUT, Net, sha, obs
from pathlib import Path
from train import batch, likelihood
import torch, collections, json, math, copy

def demonstrations(path,spec):
    record=json.loads(path.read_text())
    job=Path(record['job'])
    assert sha(job/'bot.wz')==record['package']
    rows=collections.defaultdict(list)
    lines=(job/'rbot3.0.log').read_text().splitlines()
    frames={}
    for line in lines:
        tag,_,raw=line.partition('@')
        if tag=='WZMP1':
            f=json.loads(raw)['frame']
            frames[f['seq']]=obs(f)
    for line in lines:
        tag,_,raw=line.partition('@')
        if tag in ('TACTIC','TOPIC','SPEC'):
            seq,*a=json.loads(raw)
            if seq not in frames:continue
            x=frames[seq]+[0.]*5+[0.,2.]
            def add(h,label,options=None,features=None):
                choices=spec['heads'][h]
                legal=None if options is None else [choices.index(o) for o in options]
                i=choices.index(label) if features is None else label
                rows[h].append((x,i,legal,0.,features,1))
            if tag=='SPEC':
                role,body,drive=a
                if role!='cyborg':
                    add('body',body)
                    add('drive',drive)
            elif tag=='TOPIC':
                add('lab',a[0],['wait',*dict.fromkeys(a[1])])
            else:
                dx,dy,hp,rng,ground,kind,target,items=a
                reach=rng/128
                features=[]
                distances=[]
                ids=[]
                for uid,ox,oy,health,*flags in items:
                    dist=math.hypot(dx-ox,dy-oy)
                    distances.append(dist)
                    ids.append(uid)
                    features.append([ox/37,oy/150,health/100,dist/150,*flags,
                                     int(dist<=reach),min(2,dist/max(1,reach)),min(2,dist/10)])
                near=min(distances,default=math.inf)
                x=frames[seq]+[dx/37,dy/150,1-hp/100,rng/2048,ground,int(near<=reach),min(2,near/max(1,reach))]
                add('order',{2:'move',28:'scout',3:'attack',14:'rtr'}[kind])
                if target is not None and len(ids)>1:
                    add('target',ids.index(target),features=features)
    return rows

def refine():
    torch.manual_seed(811)
    old=Net.load(OUT/'update1')
    spec=copy.deepcopy(old.spec)
    spec['inputs']=33
    spec['heads'].update(target=list(range(11)),priority=['lab','build','production'])
    net=Net(spec)
    with torch.no_grad():
        for name,tensor in old.state_dict().items():
            dest=net.state_dict()[name]
            dest.zero_()
            dest[tuple(slice(0,n) for n in tensor.shape)]=tensor
    paths=sorted((OUT/'teacher').glob('external-*.json'))
    assert len(paths)>=3
    rows=collections.defaultdict(list)
    for path in paths[:-1]:
        for h,s in demonstrations(path,spec).items():rows[h].extend(s)
    train={h:batch(h,s,net) for h,s in rows.items()}
    test={h:batch(h,s,net) for h,s in demonstrations(paths[-1],spec).items()}
    def evaluate():
        with torch.no_grad():
            return {h:round(-likelihood(net,h,b)[0].mean().item(),4) for h,b in test.items()}
    report=dict(training=[p.stem for p in paths[:-1]],held_out=paths[-1].stem,
                samples={k:len(v) for k,v in rows.items()},before=evaluate())
    # The extra columns condition the order and target heads on native weapon reach.
    # Keep the original shared representation for the other heads.
    opt=torch.optim.Adam([net.encoder.weight,*[p for h in train for p in net.heads[h].parameters()]],lr=.025)
    for _ in range(245):
        losses=[]
        for h,b in train.items():
            indices=torch.randint(len(b[0]),(128,))
            mini=tuple(a[indices] if a is not None else None for a in b)
            losses.append(-likelihood(net,h,mini)[0].mean())
        opt.zero_grad()
        sum(losses).backward()
        net.encoder.weight.grad[:,:31]=0
        opt.step()
    report['after']=evaluate()
    report['retained_heads']=[]
    for h in train:
        if h!='target' and report['after'][h]>report['before'][h]:
            net.heads[h].load_state_dict(old.heads[h].state_dict())
            report['retained_heads'].append(h)
    report['selected']=evaluate()
    net.save(OUT/'contact_checked')
    (OUT/'contact_checked/imitation.json').write_text(json.dumps(report,indent=2))
    print(report)

if __name__=='__main__':
    refine()
