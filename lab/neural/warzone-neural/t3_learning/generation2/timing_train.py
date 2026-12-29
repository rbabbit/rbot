"""T4 timing experiment. Frozen production, engineering and unit controllers."""
from t4_recovery import baseline, T4ROOT, ENTRY, MP, coverage, check_logic
from native import *
import numpy as np
from collections import Counter
OUT=PROJECT.parent/'t4-timing-500'
ORIGINAL=T4ROOT/'T4.wz'
TOTAL=500
WIDTH=8
MARKS=(0,100,250,500)
D=24
def archived():
    with zipfile.ZipFile(ORIGINAL) as z:return z.read(ENTRY).decode()
def init():
    rng=np.random.default_rng(81405)
    return dict(w=rng.normal(0,.21,(16,D)),b=np.zeros(16),head=rng.normal(0,.04,(16,2)),
        skip=np.zeros((D,2)),c=np.array([-3.8,-4.25]))
def plain(params):return {k:v.tolist() for k,v in params.items()}
def prob(net,x,phase):
    h=np.tanh(x@net['w'].T+net['b'])
    z=(h@net['head']+x@net['skip']+net['c'])[np.arange(len(x)),phase]
    y=1/(1+np.exp(-z))
    return h,y,.003+.994*y
def seed_for(idx):return int(np.random.default_rng([389231,idx]).integers(1,2147483647))
def source(net,idx):
    s=archived()
    def section(start,stop,text):
        nonlocal s
        a=s.index(start);b=s.index(stop,a+1)
        s=s[:a]+text+'\n'+s[b:]
    data='const timingBrain='+json.dumps(plain(net),allow_nan=False,separators=(',',':'))+';\nlet timingRandom='+str(seed_for(idx))+';\n'
    section('function t4Ready(', 'function t4Column(', data+(HERE/'timing.js').read_text(encoding='utf8'))
    section(' if(offensive){\n  const a=offensive;', ' if(rally){',
      ' if(offensive)offensive.peak=Math.max(offensive.peak,hp);\n timingStep(army,units,inside,fresh,active,gate,hp,foe,front,made,breach);')
    section(' if(!released&&chosen&&crew.released){','function fight(){',' return false;\n}')
    section(' const rocketLine=!!rocketsSeen', ' if((!W.length||W[14]', ' if(t4Column(army,enemies,inside))return;')
    s=edit(s,'&&(rocketLine||gameTime<1080000)&&assignGuard','&&assignGuard')
    section(' if(!rocketLine&&!W.length&&quiet()', ' const best=weapons()', '')
    section(' const good=line.filter(', ' const sorted=army.filter(', '')
    assert 'rocketLine' not in s and 't4Ready(' not in s and s.count('released=true;')==2
    original=archived()
    assert s.split('const timingBrain=')[0]==original.split('function t4Ready(')[0]
    assert s[s.index(' const sorted=army.filter('):]==original[original.index(' const sorted=army.filter('):]
    return s
def package(path,params,idx):
    path.mkdir(parents=True,exist_ok=True)
    s=source(params,idx)
    with zipfile.ZipFile(path/'T4.wz','w') as z:
        for n,v in [(ENTRY,s),(ENTRY[:-3]+'.json',json.dumps(dict(AI=dict(name='T4 Timing',js='t4.js'))))]:
            z.writestr(zipfile.ZipInfo(n),v,compress_type=zipfile.ZIP_DEFLATED)
    return path/'T4.wz'
def initial_state(net):
    return dict(net=plain(net),step=0,m=plain({k:np.zeros_like(v) for k,v in net.items()}),v=plain({k:np.zeros_like(v) for k,v in net.items()}))
def arrays(obj):return {k:np.array(v,dtype=float) for k,v in obj.items()}
def update(state,batch):
    # Independent episodes. A leave-one-game-out control variate removes the common batch outcome.
    net,m,v=[arrays(state[key]) for key in ('net','m','v')]
    step=state['step']
    scores=np.array([r['reward'] for r,seq in batch])
    advantage=scores-(scores.sum()-scores)/(len(scores)-1)
    # Keep credit from the terminal engine outcome even in a homogeneous batch.
    advantage=.85*advantage+.15*scores
    rows=[(a,q) for a,(_,seq) in zip(advantage,batch) for q in seq]
    x=np.array([q[2] for a,q in rows])
    phase=np.array([q[1] for a,q in rows])
    action=np.array([q[5] for a,q in rows]); old=np.array([q[3] for a,q in rows])
    adv=np.array([a for a,q in rows])
    assert np.allclose(prob(net,x,phase)[2],old,rtol=1e-8,atol=1e-9)
    for epoch in range(4):
        h,y,p=prob(net,x,phase)
        ratio=np.where(action,p/old,(1-p)/(1-old))
        mask=np.where(adv>0,ratio<=1.2,ratio>=.8)
        d=mask*adv*ratio*(action-p)*.994*y*(1-y)/(p*(1-p)*len(batch))
        z=np.eye(2)[phase]*d[:,None]
        dh=(z@net['head'].T)*(1-h*h)
        grads=dict(w=dh.T@x,b=dh.sum(0),head=h.T@z,skip=x.T@z,c=z.sum(0))
        step+=1
        norm=max(1,sum(float((g*g).sum()) for g in grads.values())**.5)
        for k,g in grads.items():
            g=g/norm
            m[k]=.9*m[k]+.1*g
            v[k]=.999*v[k]+.001*g*g
            net[k]+=.006*(m[k]/(1-.9**step))/(np.sqrt(v[k]/(1-.999**step))+1e-8)
            assert np.isfinite(net[k]).all()
    after=prob(net,x,phase)[2]
    return dict(step=step,net=plain(net),m=plain(m),v=plain(v)),float(np.mean(abs(after-old)))
def outcome_reward(r):
    # No credit from missing units, length of play or bot-reported target claims.
    return float(r['outcome']+.15*np.tanh((r['kills']-r['lost'])/120)+.10*np.tanh((r['structures']-r['structures_lost'])/40))
def verify_sequence(net,idx,seq):
    assert seq
    p=prob(net,np.array([a[2] for a in seq]),np.array([a[1] for a in seq]))[2]
    rng=seed_for(idx);last=-10000;phase=0;waves=0
    for (t,side,x,ch,u,flip,action,released,wave),expected in zip(seq,p):
        rng=rng*16807%2147483647
        assert len(x)==D and t>=last+10000 and side==phase and abs(ch-expected)<1e-8
        assert abs(u-rng/2147483647)<1e-10 and flip==int(u<ch)
        assert action==(('hold','attack'),('continue','withdraw'))[side][flip]
        phase^=flip;waves+=int(action=='attack')
        assert released==phase and wave==waves
        last=t
def replay_info(job):
    with (job/'match.wzrp').open('rb') as f:
        assert f.read(4)==b'WZrp'
        return json.loads(f.read(int.from_bytes(f.read(4),'big')))['gameOptions']
def observed(r,net,strict=True):
    j=Path(r['job'])
    log=(j/'engine.log').read_text(errors='replace')
    data=json.JSONDecoder().raw_decode(log.rsplit('__REPORTextended__',1)[1])[0]
    g=data['game'];a,b=data['playerData'][:2];meta=replay_info(j)
    assert 'Version: 4.7.0' in log and not g['cheated']
    assert g['gameLimit']==5400000 and g['multiTechLevel']==1 and g['baseType']==2 and g['mapName']=='RO_1v1Full_FIX'
    assert meta['game']['hash']==sha(FIX/'maps/2c-RO_1v1Full_FIX.wz') and meta['game']['gameTimeLimitMinutes']==90
    assert [v['position'] for v in meta['netplay.players'][:2]]==[a['position'],b['position']]==[0,1]
    assert a['ai']['scriptName']=='t4.js' and b['ai']==dict(scriptName='bfc_trainer.js',difficulty=2)
    assert (a['kills'],a['droidsLost'],a['structureKills'],a['structuresLost'])==(r['kills'],r['lost'],r['structures'],r['structures_lost'])
    assert r['opponent_js']==sha(SK/'bfc_trainer.js') and r['replay']==sha(j/'match.wzrp')
    assert r['bot']==sha(j/'bot.wz')
    if strict:
        with zipfile.ZipFile(j/'bot.wz') as z:assert z.read(ENTRY).decode()==source(net,r['idx'])
    events={k:[] for k in ['TIMING','T4','MUSTER','RELEASE','BUILT','REGROUP','FACILITY','TACTIC','HIRE','LINE']}
    for line in (j/'t4.0.log').open(encoding='utf8'):
        k,_,val=line.partition('@')
        if k in events:events[k].append(json.loads(val))
    seq=events['TIMING']
    assert events['MUSTER'][0][1]==15 and events['RELEASE'] and events['LINE']
    f=events['T4']
    assert f and all(y[0]-x[0]==500 for x,y in zip(f,f[1:]))
    assert any(v[7] for v in f) and any(v[3] for v in events['BUILT'])
    if strict:
        verify_sequence(net,r['idx'],seq)
        assert len(events['REGROUP'])==sum(v[6]=='withdraw' for v in seq)
        assert sum(k.startswith('COUNTER ') for t,k in events['TACTIC'])==sum(v[6]=='attack' for v in seq)
    # Commands are recorded in the next observation, before this tick's orders.
    windows=[]
    for i,d in enumerate(seq):
        end=seq[i+1][0] if i+1<len(seq) else d[0]+10000
        interval=f[(d[0]-f[0][0])//500+1:(end-f[0][0])//500+1]
        counted=Counter()
        for frame in interval:counted.update(frame[7])
        windows.append(dict(t=d[0],intent=d[6],move=counted['2'],attack=counted['3'],repair=counted['14'],
            armedHP=interval[-1][4][5] if interval else None))
    record=dict(r,seed=meta['randSeed'],reward=outcome_reward(r),actions=dict(Counter(v[6] for v in seq)),
        timingSeed=seed_for(r['idx']),firstAttack=next((d[0]//1000 for d in seq if d[6]=='attack'),None),
        log=sha(j/'t4.0.log'),facilitySamples=len(events['FACILITY']),ordersAfterSwitches=sum(bool(w['move'] or w['attack']) for w in windows if w['intent'] in ('attack','withdraw')))
    return record,seq,windows


def preflight():
    baseline()
    check()
    assert not sys.flags.optimize and not list(OUT.glob('game*/launch.json'))
    assert shutil.disk_usage(OUT.parent).free>12*1024**3
    assert read(FIX/'tests/test.json')['player_0']['position']==0 and read(FIX/'tests/test.json')['player_1']['position']==1
    assert sha(MP)==read(T4ROOT/'lock.json')['engineData']
    net=init();s=source(net,1)
    assert coverage(s)==coverage(archived())
    assert s.count('timingStep(')==2
    a=s.index('let offensive=null');b=s.index('function fight(){',a)
    # Evaluate the real closure including both directions of the transition.
    harness=(HERE/'timing_checks.js').read_text()
    i=harness.index('for(let i=0;i<120;i++)')
    src=harness[:i]+s[a:b]+harness[i:]
    proc=subprocess.run(['node','-'],input=src,encoding='utf8',capture_output=True)
    if proc.returncode:raise RuntimeError(proc.stderr[-860:])
    seq=json.loads(proc.stdout);verify_sequence(net,1,seq)
    assert len(seq)>10
    # Synthetic opposing returns must change probabilities in the direction of the rewarded action.
    example=list(seq[0]);other=list(example)
    example[5]=1;other[5]=0
    updated,delta=update(initial_state(net),[({'reward':1},[example]),({'reward':-1},[other])])
    assert prob(arrays(updated['net']),np.array([example[2]]),np.array([0]))[2][0]>example[3]
    checkdir=OUT/'preflight'
    path=package(checkdir,net,1)
    subprocess.run(['node','--check','-'],input=s,encoding='utf8',check=True)
    tests=check_logic(checkdir,lambda:s,timing=True)
    assert len(tests['isolatedFactoryChoices'])==17
    historical=read(T4ROOT/'results.json')[0]
    assert observed(historical,net,False)[0]['seed']==read(T4ROOT/'T4-games.json')[0]['seed']
    assert not list(OUT.glob('game*/launch.json'))
    print('Inputs verified, decision records',len(seq),'synthetic update',round(delta,6),'weapon options',len(tests['isolatedFactoryChoices']),flush=True)
    return dict(base=sha(ORIGINAL),opponent=sha(SK/'bfc_trainer.js'),stats=sha(MP),map=sha(FIX/'maps/2c-RO_1v1Full_FIX.wz'),
        fixture=sha(FIX/'tests/test.json'),code=sha(HERE/'timing.js'),harness=sha(HERE/'timing_checks.js'),
        minutes=90,trainingGames=TOTAL,evaluationGames=0,parallel=WIDTH,milestones=MARKS)
if __name__=='__main__':print(preflight())
