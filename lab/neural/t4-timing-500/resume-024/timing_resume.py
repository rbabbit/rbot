"""Recover the exact training state and isolate invalid engine attempts."""
from timing_train import *

def sources():
    seeds=set();hashes=set()
    for p in [T4ROOT/'T4-games.json',T4ROOT/'revision-2/T4-games.json',PROJECT.parent/'t4-command-verified/games.json',
              PROJECT.parent/'t4-command/games.json',PROJECT.parent/'t4-recovery/games.json',PROJECT.parent/'t4-recovery/reserve/games.json']:
        for old in read(p):seeds.add(old['seed']);hashes.add(old['replay'])
    return seeds,hashes

def validate_config(config):
    check()
    assert sha(ORIGINAL)==config['base'] and sha(HERE/'timing.js')==config['code']
    assert sha(FIX/'tests/test.json')==config['fixture'] and sha(FIX/'maps/2c-RO_1v1Full_FIX.wz')==config['map']
    assert sha(SK/'bfc_trainer.js')==config['opponent']
    assert config['trainingGames']==TOTAL and config['parallel']==WIDTH and config['minutes']==90
    for f in ['timing_train.py','native.py','timing.js']:
        assert sha(HERE/f)==sha(OUT/'source'/f),f
    assert sha(PROJECT/'external_runner.py')==sha(OUT/'source/external_runner.py')

def load_state(n):
    path=OUT/f'checkpoints/{n:03}'
    h=read(path/'identity.json')
    state=read(path/'state.json')
    assert h['through']==n and h['params']==sha(path/'network.json') and h['bot']==sha(path/'T4.wz')
    assert state['net']==read(path/'network.json')
    with zipfile.ZipFile(path/'T4.wz') as z:assert z.read(ENTRY).decode()==source(arrays(state['net']),0)
    return state

def checked_attempt(i,net,through):
    folder=OUT/f'game{i:02}'
    r=read(folder/'native.json')
    assert r['idx']==i and r['bot']==sha(folder/'T4.wz')
    r,seq,orders=observed(dict(r,trainedThrough=through),net)
    assert r==read(folder/'verified.json') and r['replay']==sha(OUT/f'replays/{i}.wzrp')
    assert dict(decisions=seq,orders=orders)==read(folder/'timing.json')
    return r,seq

def failure(i,detail):
    p=OUT/f'game{i:02}/launch.json'
    record=dict(idx=i,error=detail.strip().splitlines()[-1][:420],scored=False)
    if p.exists():
        job=Path(read(p)['job']);record.update(job=str(job))
        if (job/'engine.log').is_file():
            log=(job/'engine.log').read_text(errors='replace')
            if 'bfc_trainer/dumbResearch.js:172' in log and 'Uncaught exception' in log:
                record['error']='BFC research script exception at dumbResearch.js line 172'
            record['engine']=sha(job/'engine.log')
    return record

def record_training(state,steps,batch):
    batch.sort(key=lambda pair:pair[0]['idx'])
    n=(steps[-1]['through'] if steps else 0)
    ids=[r['idx'] for r,seq in batch]
    past={i for step in steps for i in step['eligible']}
    assert not past.intersection(ids) and len(set(ids))==len(batch)>=2
    assert all(r['trainedThrough']==n and not r.get('excluded') for r,seq in batch)
    assert n+len(batch)<=next(m for m in MARKS if m>n)
    new,delta=update(state,batch)
    assert np.isfinite(delta) and new['step']==state['step']+4
    step=dict(through=n+len(batch),eligible=ids,probabilityChange=delta,
              decisions=sum(len(q) for _,q in batch),step=new['step'])
    return new,step

def recover():
    baseline()
    assert not sys.flags.optimize and not (OUT/'finished.json').exists()
    assert shutil.disk_usage(OUT.parent).free>12*1024**3
    config=read(OUT/'run.json');validate_config(config)
    assert config['stats']==sha(MP)
    data=read(OUT/'training.json')
    history=sorted(data['results'],key=lambda r:r['idx'])
    steps=data['steps']
    states={n:load_state(n) for n in [0]+[s['through'] for s in steps]}
    current=steps[-1]['through']
    assert states[0]==initial_state(init())
    state=states[current]
    assert len(history)==current and len(steps)*4==state['step']
    assert sorted(r['idx'] for r in history)==sorted(i for step in steps for i in step['eligible'])
    seeds,hashes=sources()
    accounted=set()
    for r in history:
        i=r['idx']
        assert i not in accounted and r['seed'] not in seeds and r['replay'] not in hashes
        assert r['replay']==sha(OUT/f'replays/{i}.wzrp') and r==read(OUT/f'game{i:02}/verified.json')
        assert r['log']==sha(Path(r['job'])/'t4.0.log')
        seeds.add(r['seed']);hashes.add(r['replay']);accounted.add(i)
    attempts=sorted(int(p.name[4:]) for p in OUT.glob('game[0-9]*') if p.is_dir() and p.name[4:].isdigit())
    errors={e['idx']:e for e in data.get('excluded',[])}
    pending=[]
    for i in attempts:
        if i in accounted or i in errors:continue
        file=OUT/f'failure-{i:03}.txt'
        if file.exists():
            errors[i]=failure(i,file.read_text(encoding='utf8'))
            continue
        r,seq=checked_attempt(i,arrays(state['net']),current)
        assert r['seed'] not in seeds and r['replay'] not in hashes
        seeds.add(r['seed']);hashes.add(r['replay']);pending.append((r,seq))
    assert len(pending)<=WIDTH
    return config,state,history,steps,list(errors.values()),pending,seeds,hashes,max(attempts,default=0)

def group_size(done):
    remaining=next(m for m in MARKS if m>done)-done
    assert remaining>=2
    return WIDTH-1 if remaining==WIDTH+1 else min(WIDTH,remaining)

def ready_to_update(done,valid):
    left=next(m for m in MARKS if m>done)-done-valid
    return valid>=2 and left!=1
