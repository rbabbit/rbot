"""Local live policy. Each training episode has a private controller, trace and replay."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid
import zipfile

import gymnasium as gym
import numpy as np
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.logger import configure
from stable_baselines3.common.buffers import RolloutBuffer
import lab_options
from train_research import wsl

ROOT = Path(__file__).resolve().parent
RUNS = Path('C:/llama/wz-runs')
CHECKPOINT = ROOT/'external_policy.zip'
BASE = ROOT.parent/'BrutalRush/GateHold.zip'
CONTROLLER = 'multiplay/skirmish/LeftSweepReserve.js'
V4 = ROOT/'bot-versions/6a570fec30cc421b9d4ca9b3429e4d41/bot.wz'
HEADS = (5,7,2,3,3,2)

def adapter():
    with zipfile.ZipFile(BASE) as z:
        raw = z.read(CONTROLLER)
    if hashlib.sha256(raw).hexdigest() != '810e8d3ad22d53469d6301a45d22f3f50eed0079505c7a88c55195b7e9c2b2f3':
        raise ValueError('Unexpected base controller')
    s = raw.decode('utf-8-sig').split('const median=')[0]
    changes = [
        ('const rbFirePlan=', 'let rbFirePlan='),
        ('const topics=early[i%5].concat(lane,rbLabs.flat());',
         '''const topics=!labAction||labAction[3]===0?early[i%5].concat(lane,rbLabs.flat()):
             labAction[3]===1?lane.concat(early[i%5],rbLabs.flat()):rbLabs.flat().concat(early[i%5]);'''),
        ('const frontGates=allowed.filter(j=>j.kind===gateType&&rbY(j.y)===38);',
         'const frontGates=allowed.filter(j=>j.kind===gateType&&rbY(j.y)===(labAction&&labAction[5]?37:38));'),
        ('money-=80;break', 'money-=80;debug("LAB_RESEARCH@"+JSON.stringify([labApplied,id]));break'),
        ('count++;money-=75', 'count++;money-=75;debug("LAB_PRODUCE@"+JSON.stringify([labApplied,"cyborg"]))'),
        ('tanks++;money-=140', 'tanks++;money-=140;debug("LAB_PRODUCE@"+JSON.stringify([labApplied,"tank"]))'),
        ('assignedSite[d.id]={x:p.x,y:p.y};', 'debug("LAB_BUILD@"+JSON.stringify([labApplied,p.kind,p.x,p.y]));assignedSite[d.id]={x:p.x,y:p.y};')
    ]
    for old,new in changes:
        if s.count(old)!=1:
            raise ValueError('Controller mismatch at '+old)
        s=s.replace(old,new)
    if 'rbAdvance' in s or 'setTimer(' in s:
        raise ValueError('Contending movement code')
    return s+'\n'+(ROOT/'external_adapter.js').read_text(encoding='utf-8')

def make_controller(model,destination,*,collect=False):
    from train_research import export
    if tuple(model.action_space.nvec)!=HEADS or model.observation_space.shape!=(26,):
        raise ValueError('Wrong checkpoint for external policy')
    base,sep,_=adapter().partition('function labTick(){')
    if not sep: raise ValueError('Adapter entry point missing')
    js=base+export(model)+(ROOT/'frozen_actor.js').read_text(encoding='utf-8')
    if collect:
        if js.count('const mpCollect=false;')!=1: raise ValueError('Missing recording switch')
        js=js.replace('const mpCollect=false;', 'const mpCollect=true;')
    with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(CONTROLLER,js)

def package(path):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('multiplay/skirmish/External.js',adapter())
        z.writestr('multiplay/skirmish/External.json',json.dumps({'AI':{'js':'External.js','name':'External'}}))

class Shape(gym.Env):
    observation_space=gym.spaces.Box(-1.,1.,(26,),dtype=np.float32)
    action_space=gym.spaces.MultiDiscrete(HEADS)
    def reset(self,*,seed=None,options=None):
        return np.zeros(26,dtype=np.float32),{}
    def step(self,action):
        raise RuntimeError('Only live Warzone episodes are supported')

def observe(f):
    w,h=f['width'],f['height']
    cap=max(1,f['capacity'])
    v=[f['time']/1800000,f['power']/10000,f['queued']/10000,f['units']/cap,
       f['health']/100,f['cyborgs']/cap,f['factories']/5,f['camps']/5,f['labs']/5,
       f['idle']/5,f['buildings']/150,f['trucks']/15,f['deaths']/200,
       f['x']/w,f['y']/h,f['advance'],f['spread']/50,f['moving'],f['enemies']/150,
       f['ex']/w,f['ey']/h,f['visibleBuildings']/100,f['gates'][0]/29,f['gates'][1]/29,
       f['home'][1]/h,f['goal'][1]/h]
    v=np.clip(np.array(v,dtype=np.float32),-1,1)
    if not np.isfinite(v).all() or f['player']!=0:
        raise ValueError('Invalid observation')
    return v

def command(f,a):
    if len(a)!=len(HEADS) or any(type(x)!=int or not 0<=x<n for x,n in zip(a,HEADS)):
        raise ValueError('Invalid actor decision')
    x=round(4+(f['width']-9)*a[0]/(HEADS[0]-1))
    y=round(f['home'][1]+(f['goal'][1]-f['home'][1])*a[1]/(HEADS[1]-1))
    return dict(seq=f['seq'],time=f['time'],action=a,target=[x,y])

def load_model(path=CHECKPOINT):
    options=lab_options.from_environment()
    if path.exists():
        return PPO.load(path,env=Shape(),device='cpu',**options)
    if path!=CHECKPOINT: raise FileNotFoundError(path)
    return PPO('MlpPolicy',Shape(),n_steps=128,batch_size=32,device='cpu',
               **{**dict(n_epochs=2,gamma=.995,gae_lambda=.97),**options},
               policy_kwargs=dict(net_arch=[64,64]),seed=411)

def run(job,model=None,deterministic=False,*,observe=observe,command=command):
    args=['wsl.exe','-d','Ubuntu-24.04','--exec','/usr/bin/python3','-I','-u',
          wsl(ROOT/'external_runner.py'),wsl(job)]
    result=None
    with (job/'controller.jsonl').open('x',encoding='utf-8') as out, (job/'runner.log').open('w') as err, subprocess.Popen(
            args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,encoding='utf-8',errors='replace',bufsize=1) as proc:
        try:
            for line in proc.stdout:
                msg=json.loads(line)
                if 'error' in msg: raise RuntimeError(msg['error'])
                if msg.get('complete'): result=msg
                if 'observation' not in msg: continue
                f=msg['observation']
                obs=observe(f)
                with torch.no_grad():
                    a,value,logp=model.policy(torch.tensor(obs[None,:]),deterministic=deterministic)
                cmd=command(f,a[0].tolist())
                proc.stdin.write(json.dumps(cmd)+'\n')
                proc.stdin.flush()
                row=dict(**cmd,obs=obs.tolist(),value=value.item(),logp=logp.item(),frame=f)
                out.write(json.dumps(row,separators=(',',':'))+'\n')
                out.flush()
                if f['seq']==1 or f['seq']%25==0:
                    print('Python policy',cmd,flush=True)
            if proc.wait(timeout=15)!=0 or not result or (job/'match.wzrp').stat().st_size<100:
                raise RuntimeError('Engine failed or missing replay. See '+str(job))
        finally:
            if proc.poll() is None:
                (job/'stop').touch()
                proc.stdin.close()
                try: proc.wait(timeout=6)
                except subprocess.TimeoutExpired: proc.kill()
    (job/'outcome.json').write_text(json.dumps(result))
    return result

def start_episode():
    torch.set_num_threads(1)
    job=RUNS/('external-'+uuid.uuid4().hex)
    job.mkdir()
    model=load_model()
    torch.seed()  # PPO.load restores the initialization seed. Explore independently each game.
    package(job/'bot.wz')
    model.save(job/'before.zip')
    print('External episode',job,model.num_timesteps,flush=True)
    run(job,model)
    return job

def trace(job,*,command=command):
    import math
    rows=[json.loads(line) for line in (job/'controller.jsonl').read_text().splitlines()]
    result=json.loads((job/'outcome.json').read_text())
    logs=(job/'engine.log').read_text(encoding='utf-8',errors='replace')
    get=lambda tag:[json.loads(line.split('@',1)[1]) for line in logs.splitlines() if line.startswith('LAB_'+tag+'@')]
    acks=get('ACK')
    if get('TIMEOUT') or len(acks)<2 or len(rows)-len(acks) not in (0,1):
        raise ValueError('Incomplete bridge sequence, checkpoint left unchanged')
    orders=get('ORDER')
    lookup={(o['seq'],o['id']):o for o in orders}
    if len(lookup)!=len(orders):
        raise ValueError('Duplicate order')
    from collections import Counter
    counts=Counter(o['seq'] for o in orders)
    for i,(r,ack) in enumerate(zip(rows,acks),1):
        if 'feedback' in r['frame']:
            r.update({k:ack[k] for k in ('actual','roles','accepted','used')})
        if (ack['seq']!=i or r['seq']!=i or ack['action']!=r['action'] or ack['target']!=r['target']
            or not 0<=ack['time']-r['time']<=5000 or ack['accepted']!=counts[i]
            or r['target']!=command(r['frame'],r['action'])['target']):
            raise ValueError('Invalid acknowledgement '+str(i))
    seen=moved=closer=matched=0
    example=None
    for pos in get('POS'):
        o=lookup[(pos['seq'],pos['id'])]
        xy=[pos['x'],pos['y']]
        if pos['time']<=o['time']: raise ValueError('Out-of-order sample')
        seen+=1
        moved+=int(xy!=o['from'])
        matched+=int(pos['order']==o['kind'])
        if math.dist(xy,o['target'])<math.dist(o['from'],o['target']):
            closer+=1
            if not example and pos['order']==o['kind']:
                example=dict(**o,after=xy,afterTime=pos['time'],order=pos['order'])
    if not example: raise ValueError('No movement with matching native order')
    proof=dict(decisions=len(acks),pending=len(rows)-len(acks),orders=len(orders),observed=seen,
               moved=moved,closer=closer,matched=matched,example=example,
               research=len(get('RESEARCH')),production=len(get('PRODUCE')),builds=len(get('BUILD')))
    if any('role' in o for o in orders):
        proof['roles']=dict(Counter(o['role'] for o in orders))
        proof['repairs']=len(get('REPAIR'))
        proof['resources']=len(get('RESOURCE'))
    return rows[:len(acks)],result,proof

def actor_hash(model):
    digest=hashlib.sha256()
    for module in (model.policy.mlp_extractor.policy_net,model.policy.action_net):
        for tensor in module.parameters():
            digest.update(tensor.detach().cpu().numpy().tobytes())
    return digest.hexdigest()

def update(model,rows,terminal,*,endings=None,scores=None):
    n=len(rows)
    if n<2: raise ValueError('Too few decisions')
    buf=RolloutBuffer(n,model.observation_space,model.action_space,device='cpu',
                      gae_lambda=model.gae_lambda,gamma=model.gamma,n_envs=1)
    model.rollout_buffer=buf
    model.set_logger(configure(folder=None,format_strings=[]))
    # Do not replay a stale trajectory against a different policy.
    x=torch.tensor([r['obs'] for r in rows],dtype=torch.float32)
    a=torch.tensor([r['action'] for r in rows])
    with torch.no_grad():
        values,logp,_=model.policy.evaluate_actions(x,a)
    if not torch.allclose(logp,torch.tensor([r['logp'] for r in rows]),atol=1e-5):
        raise ValueError('Actor changed since collection')
    if endings is None:endings={n-1:terminal}
    if n-1 not in endings: raise ValueError('Missing terminal reward')
    masked=len(model.action_space.nvec)==16 and ('feedback' in rows[0]['frame'] or 'roles' in rows[0])
    if masked:
        import credit
        mask=credit.masks(rows,endings)
        credit.rewards(rows,endings,scores)
    for i,r in enumerate(rows):
        if masked:
            r['credit']=mask[i].tolist()
            reward=r['reward']
        elif i in endings:
            reward=endings[i]
        else:
            f,g=r['frame'],rows[i+1]['frame']
            # Small changes in surviving force and infrastructure, plus the terminal result.
            reward=.001*(g['units']-f['units'])+.0005*(g['buildings']-f['buildings'])
        r['reward']=reward
        buf.add(x[i:i+1].numpy(),a[i:i+1].numpy(),np.array([reward],np.float32),
                np.array([i==0 or i-1 in endings]),values[i],logp[i:i+1])
    buf.compute_returns_and_advantage(torch.zeros(1),np.array([True]))
    if masked:credit.optimise(model,x,a,mask)
    else:model.train()
    model.num_timesteps+=n
    if not all(torch.isfinite(p).all() for p in model.policy.parameters()):
        raise ValueError('Nonfinite training result')

def terminal_reward(result):
    us,other=(p['usertype'] for p in result['players'])
    if us=='loser' or other=='winner':return -1.
    if us=='winner' or other=='loser':return 1.
    if us=='draw' or (us==other=='contender' and result['seconds']>=1800):return 0.
    raise ValueError('Unresolved Warzone result')

def finish(job, *, load_model=load_model, command=command, checkpoint=CHECKPOINT, mode="external"):
    torch.set_num_threads(1)
    rows,result,proof=trace(job,command=command)
    model=load_model(job/'before.zip')
    before=actor_hash(model)
    if checkpoint.exists() and actor_hash(load_model())!=before:
        raise ValueError('Newer checkpoint exists')
    terminal=terminal_reward(result)
    scores={}
    if mode=='combined':
        import credit
        proof['nativeScore']=credit.native_score(job,result)
        scores[len(rows)-1]=proof['nativeScore']
    update(model,rows,terminal,scores=scores)
    after=actor_hash(model)
    if before==after: raise ValueError('Actor did not change')
    model.save(job/'after.zip')
    reloaded=load_model(job/'after.zip')
    if actor_hash(reloaded)!=after or reloaded.num_timesteps!=model.num_timesteps:
        raise ValueError('Checkpoint reload failed')
    row=dict(job=str(job),reward=terminal,weights_changed=True,timesteps=model.num_timesteps,
             timed_out=terminal==0 and result['seconds']>=1800,
             actor_before=before,actor_after=after,**proof)
    (job/'proof.json').write_text(json.dumps(row,indent=2))
    (job/'experience.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    pending=checkpoint.with_suffix('.pending')
    pending.write_bytes((job/'after.zip').read_bytes())
    pending.replace(checkpoint)
    with (ROOT/(mode+'_results.jsonl')).open('a') as f:
        f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    return row

if __name__=='__main__':
    finish(start_episode())
