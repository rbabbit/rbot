"""Population learning. Each child plays five unshared games, promoted by held-out results only."""
from adapt_train import *
from functools import lru_cache
from datetime import datetime,timezone
import os
root=HOUR/'cycles'
root.mkdir(exist_ok=True)
@lru_cache(None)
def measured(name):
    return metrics(name)
def soft(labels,sharpness):
    scores=[measured(k)['rank'] for k in labels]
    weights=np.exp((np.array(scores)-max(scores))*sharpness)
    return dict(zip(labels,(weights/sum(weights)).tolist()))

def mix(parent,tutor,mass):
    for h in ('tank','borg','lab','drive','body'):
        v=parent['prior'][h]
        w=tutor['prior'][h]
        parent['prior'][h]={k:(1-mass)*v.get(k,0)+mass*(w.get(k,0)+tutor['bias'].get(h,{}).get(k,0)) for k in sorted(set(v)|set(w))}
def modify(a,rng,scale):
    def step(tbl,key,width,lo,hi):
        tbl[key]=min(hi,max(lo,tbl[key]+scale*width*rng.normalvariate(0,1)))
    # These bounds govern search, not game actions.
    step(a,'engage',2,-10,15);step(a,'reach',1.5,-10,14)
    step(a,'keep',1.4,-5,18);step(a,'settle',1.25,-4,9)
    step(a,'repair',2,-12,10);step(a,'contact',.65,-4,4)
    step(a,'offset',.28,-3,3);step(a,'inertia',.28,-4,2)
    step(a,'mass',.6,-3,5);step(a,'scout',1.5,-6,12)
    step(a,'center',.9,-2,8);step(a,'focus',1.3,0,11)
    step(a,'rally',.07,0,1);step(a,'distance',2,-9,8)
    step(a,'far',2,-8,10)
    for i in range(len(a['aim'])):step(a['aim'],i,1.5,-18,18)
    for h in ('tank','borg','lab','drive','body'):
        step(a['trust'],h,.05,.2,1)
        a['temp'].setdefault(h,1)
        step(a['temp'],h,.18,.35,2.4)
        # Mutate research, designs and spending, including previously unseen weapons.
        for k in sorted(a['prior'][h]):
            if rng.random()<.45:step(a['prior'][h],k,1.6,-5,22)
    for h in ('build','borg','tank','lab'):
        a['bias'].setdefault(h,{}).setdefault('wait',0)
        step(a['bias'][h],'wait',2,-7,15)
    b=a['bandit']
    step(b,'study',.5,.2,4);step(b,'shared',.16,0,1)
    step(b,'loss',.2,.05,1.5);step(b,'scale',75,40,900)
    step(b,'transfer',85,20,750);step(b,'adapt',75,40,620)
    return a

def learn(generation,parents,experiences,previous,controller,seed=879):
    rng=random.Random(seed+generation)
    top=sorted(parents,key=lambda k:measured(k)['rank'],reverse=True)[:4]
    weights=soft(top,75)
    tutors=soft(previous,110)
    scores={k:measured(k) for k in set(parents+previous)}
    entry=dict(generation=generation,seed=seed+generation,parents=weights,tutors=tutors,labels=experiences,metrics=scores,children=[])
    for i in range(2):
        name=f'g{generation:02d}'+('a' if i==0 else 'b')
        parent=top[0] if i==0 else rng.choices(top,weights=list(weights.values()))[0]
        a=traits(parent)
        tutor=rng.choices(previous,weights=list(tutors.values()))[0]
        mix(a,traits(tutor),rng.uniform(.1,.45) if generation>1 else rng.uniform(.5,.85))
        a=modify(a,rng,.66 if i==0 else 1.25)
        b=a['bandit']
        b['model']=regress(experiences,b['loss'],rng.uniform(180,800))
        a['trained']=experiences
        a['tutor']=tutor
        export(name,a,controller=controller,parent=parent)
        entry['children'].append(name)
    (root/f'{generation:02d}-training.json').write_text(json.dumps(entry,indent=1))
    return entry['children']

def loop(start,n,deadline,controller):
    adaptive=['online','explorer','blend1','blend2']
    profiled=['machine_gun','cannon','volley','arc','screen','formation']
    for g in range(1,start):
        adaptive+=read(root/f'{g:02d}-training.json')['children']
    for g in range(start,start+n):
        if time.time()>=deadline or (root/'pause').exists():break
        start_time=time.time()
        for name in adaptive:
            assert len(rows(name))==5
            if not (HOUR/name/'feedback.json').exists():brief(name)
        labels=learn(g,adaptive,adaptive.copy(),profiled+adaptive,controller)
        print('Playing',labels,'UTC',datetime.now(timezone.utc).strftime('%H:%M:%S'),flush=True)
        games([(name,name) for _ in range(5) for name in labels])
        for name in labels:brief(name)
        scored={k:measured(k) for k in labels}
        (root/f'{g:02d}-result.json').write_text(json.dumps(dict(seconds=time.time()-start_time,scores=scored),indent=1))
        print('Result',scored,flush=True)
        adaptive+=labels
if __name__=='__main__':
    loop(int(sys.argv[1]),int(sys.argv[2]),datetime.fromisoformat(sys.argv[3]).timestamp(),sys.argv[4] if len(sys.argv)>4 else 'choice.js')
