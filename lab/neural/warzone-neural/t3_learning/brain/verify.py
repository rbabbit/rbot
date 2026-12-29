"""Trace forecasts to accepted native actions, completions, and later observations."""
from data import ROOT,HERE,ar,HORIZON,save
import collections as co,json,numpy as np,sys
from pathlib import Path

def verify(r):
    job=Path(r['job']); dest=ROOT/r['version']
    assert r['package']==ar.sha(job/'bot.wz')==ar.sha(dest/'bot.wz')
    assert r['score']==ar.credit.native_score(job,ar.read(job/'outcome.json'))
    assert r['replay']==ar.sha(job/'match.wzrp')
    events=[]; forecast={}; checked=set(); changed=co.Counter(); chosen=co.defaultdict(co.Counter)
    native=co.Counter();seen=set();fired=set();moved=set();positions={};frame=None
    targets=0; queued={}; done=co.Counter();tech=[];built=co.Counter();n=0;loss=0;count=0;xs=[]
    examples={};changes_completed=co.Counter();residuals=co.defaultdict(list); decisions=co.Counter()
    for line in (job/'rbot3.0.log').read_text().splitlines():
        tag,sep,s=line.partition('@')
        if tag not in {'FRAME','DO','UNIT','TECH','PRED','EVAL','SITE'}:continue
        a=json.loads(s)
        if tag=='FRAME':
            t,state,vis=a
            seen={v[0] for v in vis}
            if frame is None:
                assert [round(state[i]*k) for i,k in [(3,150),(4,30),(16,5),(18,5),(19,5),(20,40)]]==[0,4,5,5,5,40]
            frame=t
            loss=4+n-round(state[3]*150+state[4]*30)
            force=state[3]*state[6]*150
            xs.append([t,loss,force])
        elif tag=='PRED':
            when,seq,h,obj,before,key,expected,choices=a
            assert frame==when and seq not in forecast
            assert max(choices,key=lambda o:o[4])[0]==key and max(choices,key=lambda o:o[3])[0]==before
            assert np.isfinite(expected).all()
            forecast[seq]=(when,h,key,expected,loss,force)
            decisions[h]+=1;chosen[h][key]+=1
            if key!=before:changed[h]+=1
            if h!='plan':queued[obj]=(when,h,before,key)
            elif key!=before:examples.setdefault(h,[when,before,key])
        elif tag=='EVAL':
            when,seq,actual,adj=a
            ts,h,key,expected,d0,f0=forecast[seq]
            assert ts+HORIZON[h]<=when<ts+HORIZON[h]+2000 and seq not in checked
            assert np.allclose([loss-d0,force-f0],actual)
            checked.add(seq)
            residuals[h].append(np.array(expected[:2])-actual)
        elif tag=='DO':
            obj,ok,info=a
            op=info[0]
            if not ok:continue
            if op in ['lab','tank','borg'] and info[1]!='wait':
                assert queued[obj][1]==op and queued[obj][3]==info[1]
                if op=='lab':queued[info[1]]=queued[obj]
            if op in ['attack','move','keep','scout','rtr','stop']:
                native[op]+=1
                pt=info[1:3]
                if obj in positions and pt!=positions[obj]:moved.add(obj)
                positions[obj]=pt
                if info[7] and info[7]>0:fired.add(obj)
                if op=='attack':
                    assert info[5] in seen
                    targets+=1
        elif tag=='SITE':native['sites']+=1
        elif tag in ['TECH','UNIT']:
            if tag=='TECH':
                when,key=a;id=key;tech.append(key)
            else:
                when,uid,id,key=a;n+=1
                if key==3:key='Spade1Mk1'
                built[key]+=1
            if id in queued:
                ts,h,before,jobkey=queued.pop(id)
                if jobkey==key:
                    done[h]+=1
                    if before!=jobkey:
                        changes_completed[h]+=1
                        examples.setdefault(h,[ts,before,jobkey,when])
    assert checked=={i for i,(t,h,*_) in forecast.items() if t+HORIZON[h]<=frame}
    assert n==r['built'] and moved and fired and targets
    return dict(job=job.name,version=r['version'],replay=r['replay'],result=r['outcome'],seconds=r['seconds'],score=r['score'],
        orders=dict(native),different_positions=len(moved),positive_lastFired=len(fired),forecasts=decisions,changed=changed,
        completed=done,changed_completed=changes_completed,examples_ms=examples,feedback=len(checked),
        live_rmse={h:np.sqrt(np.mean(np.square(v),axis=0)).tolist() for h,v in residuals.items()},
        plans=chosen['plan'],built=built,research=tech,requested=chosen)
if __name__=='__main__':
    ar.check()
    for label in sys.argv[1:]:
        report=[verify(r) for r in ar.rows(label)]
        assert report
        save(ROOT/label/'results.json',report)
        for item in report:print({k:v for k,v in item.items() if k not in ['research','requested','replay','job']})