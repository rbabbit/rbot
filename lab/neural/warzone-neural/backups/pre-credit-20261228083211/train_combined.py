"""Joint GateHold actor. Standalone JS and live Python share actions and observations."""
import json, uuid, zipfile
import numpy as np
import torch
import gymnasium as gym
from stable_baselines3 import PPO
import train_external as base
import demonstration, lab_options
from train_research import export

ROOT=base.ROOT
CHECKPOINT=ROOT/'combined_policy.zip'
HEADS=(3,4,2,3,3,2,3,2,2,2,2,2,3,3,3,3)
NAMES=('lane','objective','order','research','mix','gates','budget','reverse','resources',
       'build','factory','repair','scouts','defence','retreat','spacing')

class Shape(base.Shape):
    observation_space=gym.spaces.Box(-1.,1.,(38,),dtype=np.float32)
    action_space=gym.spaces.MultiDiscrete(HEADS)
    def reset(self,*,seed=None,options=None):
        return np.zeros(38,dtype=np.float32),{}

def observe(f):
    extra=np.asarray(f['extra'],np.float32)
    if extra.shape!=(12,) or not np.isfinite(extra).all():raise ValueError('Bad combined frame')
    return np.concatenate((base.observe(f),np.clip(extra,-1,1)))

def command(f,a):
    if len(a)!=len(HEADS) or any(type(x)!=int or not 0<=x<n for x,n in zip(a,HEADS)):
        raise ValueError('Invalid combined decision')
    if (f['width'],f['height'])!=(37,150):raise ValueError('Expected RO 1v1 map')
    y=(30,122,140,34)[a[1]]
    if f['home'][1]>f['goal'][1]:y=f['height']-1-y
    return dict(seq=f['seq'],time=f['time'],action=a,target=[[9,18,27][a[0]],y])

def initialise(model):
    # Supervise the macro objective from actual winning GateHold navigation logs.
    # Only use common features. Never treat a teacher action as an on-policy PPO sample.
    examples=[]
    for line in (ROOT/'navigation_results.jsonl').read_text().splitlines():
        row=json.loads(line)
        if row.get('reward')!=1:continue
        from lab_status import safe_job
        job=safe_job(row['job'])
        if not job or not (job/'engine.log').is_file():continue
        stage=0
        for s in (job/'engine.log').read_text(errors='replace').splitlines():
            if s.startswith('DRIVE '):stage=1
            if s.startswith('REGROUP '):stage=0
            if not s.startswith('NAV_STEP@'):continue
            r=json.loads(s[9:])
            v=r['obs']
            # Time, army count, average coordinates without using the label as input.
            examples.append(([r['time']/1800000,v[5],v[0]*36/37,v[1]*149/150],stage))
    # Seed sensible independent categorical priors for the other controls.
    preferences=[(.78,.14,.08),(.58,.24,.10,.08),(.3,.7),(.87,.09,.04),(.16,.72,.12),(.6,.4),
                 (.77,.18,.05),(.94,.06),(.24,.76),(.06,.94),(.04,.96),(.7,.3),(.21,.6,.19),
                 (.36,.48,.16),(.48,.4,.12),(.22,.64,.14)]
    actor=model.policy.action_net
    net=model.policy.mlp_extractor.policy_net
    with torch.no_grad():
        actor.bias.copy_(torch.tensor([np.log(p) for head in preferences for p in head]))
    if examples and any(y for _,y in examples):
        x=torch.zeros(len(examples),38)
        x[:,[0,3,13,14]]=torch.tensor([v for v,_ in examples])
        y=torch.tensor([a for _,a in examples])
        # Limit the demonstration to the two observed objectives.
        optim=torch.optim.Adam([*net.parameters(),*actor.parameters()],lr=.003)
        for _ in range(55):
            scores=actor(net(x))[:,3:5]
            loss=torch.nn.functional.cross_entropy(scores,y,label_smoothing=.09)
            optim.zero_grad()
            loss.backward()
            optim.step()
        # Ensure unrelated features do not dominate the learned two-way preference.
        with torch.no_grad():
            keep=net[0].weight[:,[0,3,13,14]].clone()
            net[0].weight.mul_(.1)
            net[0].weight[:,[0,3,13,14]]=keep
        model.demonstration_frames=len(examples)
        print('Imitated rally / push from',len(examples),'winning local navigation frames',flush=True)

def load_model(path=CHECKPOINT):
    opts=lab_options.from_environment()
    if path.exists():return PPO.load(path,env=Shape(),device='cpu',**opts)
    if path!=CHECKPOINT:raise FileNotFoundError(path)
    model=PPO('MlpPolicy',Shape(),n_steps=128,batch_size=32,device='cpu',
              **{**dict(n_epochs=2,gamma=.995,gae_lambda=.97),**opts},
              policy_kwargs=dict(net_arch=[64,64]),seed=729)
    initialise(model)
    return model

def adapter():
    src=base.adapter()
    def change(old,new):
        nonlocal src
        if src.count(old)!=1:raise ValueError('GateHold hook mismatch '+old)
        src=src.replace(old,new)
    change('if(!structureIdle(l)||money<80)continue;',
           'if(!structureIdle(l)||money<80||(labAction&&money<[80,300,900][labAction[6]]))continue;')
    change('for(const id of topics){','for(const id of (labAction&&labAction[7]?topics.slice().reverse():topics)){')
    change('for(const c of idleC){','for(const c of idleC){if(labAction&&!labAction[10])break;')
    change('if(body==="Body5REC"', 'if(labAction&&!labAction[10])break;\n  if(body==="Body5REC"')
    change('s.health<100','s.health<(labAction&&labAction[11]?50:100)')
    change('rbRepairs++;','rbRepairs++;debug("LAB_REPAIR@"+JSON.stringify([labApplied,d.id,s.id]));')
    change('const front=rbFront.filter(','''if(labAction&&labAction[8])managementInfrastructure(idle,spend);
 if(labAction&&!labAction[9])return;
 const front=rbFront.filter(''')
    infra='const managementSites'+(ROOT/'neural_management.js').read_text().split('const managementSites')[1]
    infra=infra.replace('managementPlan()','[labAction[3],0,labAction[8]]').replace('managementSites[key] = gameTime;',
         'managementSites[key] = gameTime;debug("LAB_RESOURCE@"+JSON.stringify([labApplied,kind]));')
    sense=demonstration.sense().replace('const contacts=enemy.filter','contacts=enemy.filter')
    return (src.split('let labSeq')[0]+sense+infra+'\nconst jointHeads='+json.dumps(HEADS)+';\n'+
            src[src.index('function labProgress'):src.index('function labApply')]+
            (ROOT/'combined_orders.js').read_text()+'\n'+src[src.index('function labTick'):])

def make_controller(model,destination,*,collect=False):
    if tuple(model.action_space.nvec)!=HEADS or model.observation_space.shape!=(38,):raise ValueError('Wrong combined checkpoint')
    code=adapter().split('function labTick(){')[0]+export(model)
    frozen=(ROOT/'frozen_actor.js').read_text()
    frozen=frozen.replace('f.goal[1]/h]', 'f.goal[1]/h,...f.extra]').replace('[5,7,2,3,3,2].map','jointHeads.map')
    frozen=frozen[:frozen.index('    const round=')]+'''    const y=[30,122,140,34][action[1]];
    return {seq:f.seq,time:f.time,action,target:[[9,18,27][action[0]],f.home[1]>f.goal[1]?h-1-y:y]};
}
'''+frozen[frozen.index('function labTick'):]
    frozen=frozen.replace('accepted:labReceipts.length','accepted:labReceipts.length,roles:lastRoles,actual:route.target')
    if collect:frozen=frozen.replace('const mpCollect=false;', 'const mpCollect=true;')
    with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as z:z.writestr(base.CONTROLLER,code+frozen)

def episode():
    torch.set_num_threads(1)
    model=load_model()
    torch.seed()
    job=base.RUNS/('combined-'+uuid.uuid4().hex)
    job.mkdir()
    print(job,flush=True)
    import arena,os
    opponent=os.environ.get('WZ_RIVAL','Rotate')
    if opponent=='Rotate':
        count=len((ROOT/'combined_results.jsonl').read_text().splitlines()) if (ROOT/'combined_results.jsonl').exists() else 0
        opponent=['BFC','SelfPlay','GateHold','Version4'][count%4]
    print('Opponent',opponent,flush=True)
    arena.spar(job,opponent,model=model)
    model.save(job/'before.zip')
    with zipfile.ZipFile(job/'bot.wz','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('multiplay/skirmish/External.js',adapter())
        z.writestr('multiplay/skirmish/External.json',json.dumps({'AI':{'name':'External','js':'External.js'}}))
    base.run(job,model,observe=observe,command=command)
    return base.finish(job,load_model=load_model,command=command,checkpoint=CHECKPOINT,mode='combined')

if __name__=='__main__':episode()
