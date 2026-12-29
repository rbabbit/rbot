"""State-conditioned action prior, weighted by verified end-of-game exchange rate.
Use the first group's general/economic player inputs to avoid identifying strategies by loadout.
No scripted counter tables, required technologies or waypoint coordinates.
"""
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

def distill(samples,ids,tr,states,n_actions,records):
    rewards={}
    for rec in records:
        v=rec['score']
        rewards[rec['job']]=v['kills']/max(1,v['droidsLost'])
    population=np.array([rewards[j] for j in sorted({r[0] for i,r in enumerate(samples) if tr[i]})])
    # Order statistics keep an anomalous battle from taking over training.
    weight=torch.tensor([(.1+np.mean(population<=rewards[r[0]]))**3 for r in samples],dtype=torch.float32)
    idx=torch.tensor(ids,dtype=torch.long)
    used=torch.tensor(np.flatnonzero(tr))
    x=states[:,:27]
    net=nn.Sequential(nn.Linear(x.shape[1],24),nn.Tanh(),nn.Linear(24,n_actions))
    opt=torch.optim.AdamW(net.parameters(),lr=.008,weight_decay=.04)
    for _ in range(16):
        for b in used[torch.randperm(len(used))].split(192):
            loss=F.cross_entropy(net(x[b]),idx[b],reduction='none')
            opt.zero_grad()
            (weight[b]*loss).mean().backward()
            opt.step()
    return {k:v.detach().tolist() for k,v in net.state_dict().items()}