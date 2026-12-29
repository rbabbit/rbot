"""Use the t3 trajectory trainer with a native two-intent Cannon plan space."""
from match import ar,ROOT,HERE,play
from assemble import assemble,BRAIN
from pathlib import Path
import sys,json,numpy as np,torch,collections,subprocess,time
sys.path.insert(0,str(BRAIN))
from data import timeline,HORIZON,save,BASE
from fit import fit,ARCH
ar.HOUR=ROOT

def lines(row):
    job=Path(row['job'])
    assert row['package']==ar.sha(job/'bot.wz')==ar.sha(ROOT/row['version']/'bot.wz')
    assert row['replay']==ar.sha(job/'match.wzrp')
    assert ar.credit.native_score(job,ar.read(job/'outcome.json'))==row['score']
    events=[]
    for line in (job/'rbot3.0.log').read_text().splitlines():
        tag,_,s=line.partition('@')
        if tag in ('CONFIG','UNIT','OBS','ACT','TECH','CHECK'):
            events.append((tag,json.loads(s)))
    assert [a for k,a in events if k=='CONFIG']==[[0,1,37,150,4,22,16]]
    assert sum(k=='UNIT' for k,_ in events)==row['built']
    assert any(k=='UNIT' and a[3]=='Cannon1Mk1' for k,a in events)
    return events

def samples(row):
    obs=[];actions=[]
    for k,v in lines(row):
        if k=='OBS':obs.append(v)
        if k=='ACT':actions.append((len(obs)-1,v))
    times=np.array([a[0] for a in obs])
    assert min(np.diff(times))>0
    assert all(np.isfinite(a[1]).all() for a in obs)
    assert obs[0][1][3:5]==[0,4/30] and obs[0][1][16:22]==[1]*6
    kills=np.interp(times,*timeline(row))
    out=np.array([[a[2],a[3],k] for a,k in zip(obs,kills)])
    result=[]
    for i,(t,seq,h,obj,before,key,pred,opts) in actions:
        assert 0<=t-times[i]<1600
        j=times.searchsorted(t+HORIZON[h])
        if j>=len(obs):continue
        if h=='plan':key=[1-key,key]
        result.append([row['job'],t,h,key,obs[i][1],(out[j]-out[i]).tolist()])
    return result

def train():
    ar.check()
    records=sorted(ar.rows('feedback'),key=lambda r:r['start'])
    assert len(records)==5 and len({r['replay'] for r in records})==5
    data=[s for r in records for s in samples(r)]
    save(ROOT/'samples.json',data)
    c=ar.read(ARCH/'jobs.json')['catalog']
    assert ar.read(ARCH/'evidence.json')['mp']==ar.read(BASE)['stats_sha256']
    plans=np.eye(2)
    parent={};checkpoint={};metrics={};heads={}
    # Fit four games, record forecast accuracy on game five, then update once on its outcomes.
    torch.manual_seed(821)
    fifth=records[-1]['job']
    for h in HORIZON:
        before,_,metric=fit(data,h,{fifth},c,plans)
        parent[h]=before
        # Keep a copy of the pre-update checks separate from training. No test games enter the fit.
        model,live,_=fit(data,h,set(),c,plans,before,records,{fifth})
        live['keys']=[0,1] if h=='plan' else list(c['action'][h])
        assert len(live['keys'])==len(live['counts'])
        assert all(np.isfinite(np.array(w)).all() for w in model['net'].values())
        delta=sum(float(np.square(np.array(w)-np.array(before['net'][k])).sum()) for k,w in model['net'].items())**.5
        assert delta>0
        metric.update(change=delta,samples=sum(live['counts']))
        metrics[h]=metric;checkpoint[h]=model;heads[h]=live
        print(h,metric,flush=True)
    save(ROOT/'metrics.json',metrics)
    save(ROOT/'checkpoint4.json',dict(games=[r['job'] for r in records[:-1]],heads=parent))
    save(ROOT/'checkpoint5.json',dict(games=[r['job'] for r in records],heads=checkpoint))
    save(ROOT/'heads.json',heads)
    assemble(heads)

def launch():
    if not (ROOT/'updated/bot.wz').exists():train()
    subprocess.run(['node',str(HERE/'probe.cjs'),str(ROOT)],check=True)
    assert not list((ROOT/'updated').glob('*external*.json'))
    play('updated',10)

if __name__=='__main__':
    if 'wait' in sys.argv:
        started=time.monotonic()
        while len(ar.rows('feedback'))<5:
            assert time.monotonic()-started<600 and not list((ROOT/'feedback').glob('error-*.json'))
            time.sleep(2)
    launch()