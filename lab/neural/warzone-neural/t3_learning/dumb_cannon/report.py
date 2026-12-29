"""Verify candidate packages, native results and replay integrity. Aggregate the predeclared groups."""
from learn import lines,ROOT,HERE,ar,HORIZON,save,np
from pathlib import Path
import json,collections as co,statistics,csv,hashlib,zipfile
labels={'original':10,'feedback':5,'updated':10}
def summary(group):
    total=lambda k:sum(a[k] for a in group)
    return dict(games=len(group),wins=sum(a['result']==1 for a in group),losses=sum(a['result']==-1 for a in group),
            limit=sum(a['result']==0 for a in group),kills=total('kills'),lost=total('lost'),ratio=total('kills')/max(1,total('lost')),
            mean_seconds=round(statistics.mean(a['seconds'] for a in group),1),
            median_seconds=statistics.median(a['seconds'] for a in group),
            buildings_destroyed=total('buildings_destroyed'),buildings_lost=total('buildings_lost'),
            attacks=total('attacks'),defences=total('defences'),checks=total('checks'),completed_swaps=total('completed_swaps'))
def inspect(r):
    ev=lines(r)
    job=Path(r['job'])
    outcome=ar.read(job/'outcome.json')
    assert r['outcome']==ar.base.terminal_reward(outcome)
    assert (outcome['seconds']==r['seconds'] and r['seconds']>=1800) or (outcome['seconds']==r['seconds'] and r['outcome']!=0)
    a,b=outcome['players']
    raw=(job/'engine.log').read_text(errors='replace')
    report=json.JSONDecoder().raw_decode(raw.rsplit('__REPORTextended__',1)[1])[0]
    assert [p['ai']['scriptName'] for p in report['playerData'][:2]]==['rbot3.js','bfc_trainer.js']
    assert 'Local AI loaded 1' in raw and 'exited normally' in raw
    changed=co.Counter();forecasts=co.Counter();confirmed=co.Counter();orders=co.Counter()
    changed_by_value=co.Counter();created=co.Counter();tech=[];examples={}
    pending={};preds={};checked=set();peak=0;frame=None
    for tag,v in ev:
        if tag=='OBS':
            t,x,dead,force,shot=v;frame=t
            peak=max(peak,shot)
            assert np.isfinite(x).all()
        if tag=='ACT':
            t,seq,h,obj,base,key,pred,opts=v
            orders[h]+=1
            if h=='plan':orders['attack' if key else 'defend']+=1
            if base!=key:changed[h]+=1
            if pred is not None:
                assert pred==max(opts,key=lambda q:q[2])[3] and key==max(opts,key=lambda q:q[2])[0]
                assert all(np.isfinite(q[1:3]).all() for q in opts)
                if key!=max(opts,key=lambda q:q[1])[0]:changed_by_value[h]+=1
                forecasts[h]+=1
                preds[seq]=(t,h,dead,force)
            if h=='lab':pending['lab',key]=v
            if h in ('tank','borg'):pending['factory',obj]=v
        if tag=='CHECK':
            when,seq,dl,df,adj=v
            t,h,old_l,old_f=preds[seq]
            assert when==frame and seq not in checked and 0<=when-t-HORIZON[h]<1700
            assert np.allclose([dl,df],[dead-old_l,force-old_f]) and np.isfinite(adj)
            checked.add(seq)
        if tag in ('UNIT','TECH'):
            if tag=='TECH':
                end,item=v;tech.append(item)
                info=pending.pop(('lab',item),None)
            else:
                end,uid,f,item=v
                created[str(item)]+=1
                info=pending.pop(('factory',f),None)
            if info is not None:
                t,seq,h,obj,base,key,pred,opts=info
                if key==item and key!=base:
                    confirmed[h]+=1
                    examples.setdefault(h,[t,base,key,end])
    assert checked=={seq for seq,(t,h,*_) in preds.items() if t+HORIZON[h]<=frame}
    if r['version']=='updated':
        assert set(forecasts)==set(HORIZON) and checked and peak>0
    if r['version']!='original':
        assert peak and orders['plan'] and len(tech)>0
    stats=dict(group=r['version'],job=job.name,package=r['package'],replay=r['replay'],result=r['outcome'],seconds=r['seconds'],
        kills=a['kills'],lost=a['droidsLost'],built=a['droidsBuilt'],alive=a['droids'],bfc_alive=b['droids'],bfc_kills=b['kills'],
        buildings_destroyed=a['structureKills'],buildings_lost=a['structuresLost'],attacks=orders['attack'],defences=orders['defend'],
        checks=len(checked),completed_swaps=sum(confirmed.values()))
    detail=dict(**stats,unit_types=created,completed_tech=tech,peak_fired=peak,forecast_counts=forecasts,changed_from_native=changed,
                changed_by_forecast=changed_by_value,completed_changes=confirmed,examples=examples)
    return stats,detail

def run():
    ar.check()
    allrows=[];details=[];totals={}
    data={label:sorted(ar.rows(label),key=lambda r:r['start']) for label in labels}
    for label,num in labels.items():
        rows=data[label]
        assert len(rows)==num and len({r['package'] for r in rows})==1
        group=[]
        for r in rows:
            stats,detail=inspect(r)
            group.append(stats);details.append(detail)
        totals[label]=summary(group)
        print(label,totals[label],flush=True)
        allrows+=group
    assert len({r['replay'] for r in allrows})==len({r['job'] for r in allrows})==25
    assert set(ar.read(ROOT/'checkpoint5.json')['games'])=={r['job'] for r in data['feedback']}
    save(ROOT/'summary.json',totals);save(ROOT/'details.json',details)
    with (ROOT/'scores.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
    for k in ['forecast_counts','changed_from_native','changed_by_forecast','completed_changes']:
        print(k,sum((co.Counter(d[k]) for d in details if d['group']=='updated'),co.Counter()))
    ar.check()
if __name__=='__main__':run()