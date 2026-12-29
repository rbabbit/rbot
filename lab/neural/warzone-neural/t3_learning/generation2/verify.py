"""Independent, read-only checks of match provenance, replay contents and policy decisions."""
from train import *
import csv, io
def verify_native(row,external=False,entrypoint='rbot3.js'):
    j=Path(row['job'])
    n=row['idx']
    info=json.JSONDecoder().raw_decode((j/'engine.log').read_text(errors='replace').rsplit('__REPORTextended__',1)[1])[0]
    assert info['game']['gameLimit']==5400000
    us,them=info['playerData'][:2]
    with (j/'match.wzrp').open('rb') as replay:
        assert replay.read(4)==b'WZrp'
        meta=json.loads(replay.read(int.from_bytes(replay.read(4),'big')))['gameOptions']
    assert meta['game']['gameTimeLimitMinutes']==90
    assert meta['game']['hash']==sha(FIX/'maps/2c-RO_1v1Full_FIX.wz')
    assert [(p['position'],p['colour']) for p in meta['netplay.players'][:2]]==[(p['position'],p['colour']) for p in (us,them)]
    assert entrypoint in ('rbot3.js','t4.js') and us['ai']['scriptName']==entrypoint
    if entrypoint=='t4.js':assert external
    assert info['game']['mapName']=='RO_1v1Full_FIX' and us['position']==0 and them['position']==1
    assert us['droidsLost']==row['lost'] and us['kills']==row['kills'] and us['structureKills']==row['structures']
    assert us['structuresLost']==row['structures_lost']
    assert info['gameTime']//1000==row['seconds']
    assert us['usertype']=={1:'winner',0:'contender',-1:'loser'}[row['outcome']] or (row['outcome']==0 and us['usertype']=='draw')
    assert row['built']==us['droidsBuilt']
    assert us['researchComplete']==row['topics']
    assert (us['usertype']!='contender' or row['seconds']==5400)
    if external:
        assert not (j/'opponent.json').exists() and not (j/'opponent.js').exists()
        assert row['opponent']=='original' and row['opponent_js']==sha(SK/'bfc_trainer.js')
        assert them['ai']['scriptName']=='bfc_trainer.js'
    elif row['opponent']=='teacher':
        assert them['ai']['scriptName']=='Parent.js'
        assert sha(j/'opponent.js')==row['opponent_js']
        assert (j/'opponent.js').read_text(encoding='utf8')==compile_js({},'teacher',True,False)
        _,teachers=teacher_labels(row)
        assert teachers==row['teacherTicks']
    else:
        assert them['ai']['scriptName']=='SelfPlay.js'
        with zipfile.ZipFile(row['opponent']) as z:
            assert z.read('multiplay/skirmish/rbot3.js')==(j/'opponent.js').read_bytes()
    f=frames_for(row,entrypoint)
    traces=Counter();times=Counter();production=Counter()
    for t,k,v in packets(1,[row]):
        if v[0] not in (0,1):continue
        if k==112 and v[1]!=2:traces[v[0],v[2]]+=1
        if k in (113,114):times[v[0],t%500]+=1
        if k==113 and v[0]==0:
            _,offset=readNum(v,1)
            if v[offset]==0:
                size,start=readNum(v,offset+1)
                production[v[start:start+size].decode('utf8')]+=1
    assert traces[0,2]+traces[0,31]>0
    assert times[0,2]>0
    # The final half-second may have orders after the last telemetry flush.
    logged=Counter(row['audit']['templates'])
    assert production and not (logged-production), (n,logged-production)
    with zipfile.ZipFile(j/'bot.wz') as z:
        js=z.read('multiplay/skirmish/'+entrypoint).decode()
    cfg=json.loads(js.split('=',1)[1].split(';\n',1)[0])
    assert cfg['explore']!=external and not cfg['teacher']
    change={}
    initial=read(TRAIN/'initial.json')
    for key,index in [('high',2),('low',3)]:
        if key=='high' and cfg['stage']=='combat':continue
        part=[t for t in f if t[index]]
        X=np.array([t[1]+(np.eye(3)[t[12]].tolist() if key=='low' else []) for t in part])
        p=forward(as_model(cfg[key]),X)[1]
        original=forward(as_model(initial[key]),X)[1]
        assert np.allclose(p,[t[index][1] for t in part])
        if external:assert np.array_equal(p.argmax(1),[t[index][0] for t in part])
        greedy=p.argmax(1)
        change[key]=dict(meanProbabilityShift=float(abs(p-original).mean()),differentGreedy=int((greedy!=original.argmax(1)).sum()),samples=len(p),
                         topCounts=dict(zip(ACTIONS[key],np.bincount(greedy,minlength=3).tolist())))
    return dict(game=n,opponent=them['ai']['scriptName'],opponentName=them['name'],limitMinutes=meta['game']['gameTimeLimitMinutes'],
                seed=meta['randSeed'],playerColour=us['colour'],opponentColour=them['colour'],
                result=us['usertype'],seconds=row['seconds'],
                kills=us['kills'],lost=us['droidsLost'],structures=us['structureKills'],structuresLost=us['structuresLost'],
                research=us['researchComplete'],enemyResearch=them['researchComplete'],ticks=len(f),
                movePackets=traces[0,2],patrolPackets=traces[0,31],targetedAttackPackets=traces[0,3],
                tacticalOverrides=sum(t[11] for t in f),productionOrders=dict(production),policyChange=change)
def verify_all():
    check()
    from run import frozen_hashes
    hold=RUN/'evaluation'
    lock=read(hold/'lock.json')
    assert frozen_hashes()==lock['training']
    assert lock['model']==sha(TRAIN/'g3.json') and sha(RUN/'candidate/bot.wz')==lock['candidate']
    with zipfile.ZipFile(RUN/'candidate/bot.wz') as z:
        assert z.read('multiplay/skirmish/rbot3.js').decode()==compile_js(read(TRAIN/'g3.json'),'full',False,False)
    train=read(TRAIN/'memory.json')
    evaluation=read(hold/'results.json')
    assert [r['idx'] for r in train]==list(range(1,9)) and [r['idx'] for r in evaluation]==[9,10]
    rows=train+evaluation
    assert [r['idx'] for r in rows]==list(range(1,11))
    assert len({r['replay'] for r in rows})==10
    assert len({r['job'] for r in rows})==10
    assert {r['bot'] for r in evaluation}=={lock['candidate']}
    assert not {r['replay'] for r in rows}&{r['replay'] for r in read(TRAIN/'imitation.json')['sources']}
    checkpoints=[TRAIN/(k+'.json') for k in ['initial','g1','g2','g3']]
    assert len(set(map(sha,checkpoints)))==4
    alts=[]
    for before,after in zip(checkpoints,checkpoints[1:]):
        info=read(after.with_suffix('.update.json'))
        assert (info['parent'],info['checkpoint'])==(sha(before),sha(after))
        assert set(info['ids'])<=set(range(1,9))
        for n in info['ids']:
            job=Path(rows[n-1]['job'])
            with zipfile.ZipFile(job/'bot.wz') as z:
                cfg=json.loads(z.read('multiplay/skirmish/rbot3.js').decode().split('=',1)[1].split(';\n',1)[0])
            assert {k:cfg[k] for k in ('low','high')}==read(before)
        alts.extend(read(after.with_suffix('.estimates.json')))
    assert alts and all(a['match']<9 and np.isfinite(a['estimatedDelta']) for a in alts)
    reports=[verify_native(r,r['idx']>8) for r in rows]
    assert {r['seed'] for r in reports[:8]}.isdisjoint(r['seed'] for r in reports[8:])
    assert frozen_hashes()==lock['training']
    return reports,alts
if __name__=='__main__':
    reports,alts=verify_all()
    save(RUN/'verification.json',reports)
    print('Verified',len(reports),'matches and',len(alts),'alternative estimates')
    for r in reports:print(r if r['game']>8 else {k:r[k] for k in ('game','result','seconds','kills','lost','structures','structuresLost','ticks')})
