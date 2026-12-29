"""Fit initial preferences to successful Warzone research and observed unit mix."""
from review import *
from export import export
from collections import defaultdict,Counter
import math
def priors(labels):
    model=read(OUT/'round2/model.json')
    heads=model['heads']
    end=defaultdict(list)
    count={h:Counter() for h in ['tank','borg','drive','body']}
    earliest={}
    for label in labels:
        for row in rows(label):
            job=Path(row['job'])
            if row['outcome']!=-1:continue
            data=report(job)
            for r in data['researchComplete']:
                if r['position']==1:end[r['name']].append(r['time']/1000)
            if label=='control':continue
            view=HOUR/label/('view-'+job.name+'.json')
            if not view.exists():view.write_text(json.dumps(sample(job)))
            for t,wep,body,drive,y in read(view)['contacts']:
                h='borg' if wep in heads['borg'] else 'tank'
                if wep not in heads[h]:continue
                count[h][wep]+=1
                earliest[wep]=min(earliest.get(wep,1800),t/1000)
                if h=='tank':
                    for name,v in [('drive',drive),('body',body)]:
                        if v in heads[name]:
                            count[name][v]+=1
                            earliest[v]=min(earliest.get(v,1800),t/1000)
    times={k:statistics.median(v) for k,v in end.items() if k in heads['lab']}
    pref={h:{} for h in [*count,'lab']}
    for h,c in count.items():
        if not c:raise ValueError('No observation of '+h)
        for k,v in c.items():
            # Turn counts into smoothed log frequency scores. Late unlocks have shorter exposures.
            pref[h][k]=math.log1p(v)+min(3,earliest[k]/260)
    for k,t in times.items():pref['lab'][k]=max(1,17-t/75)
    return dict(prior=pref,counts=count,first=earliest,times=times,labels=labels)

def init():
    history=priors(['control','joint2','quick2'])
    (HOUR/'examples.json').write_text(json.dumps(history,indent=2))
    print(history['counts'])
    for name,drive in [('economy',0),('advance',1)]:
        opt=dict(period=1500,interval=12000,temp={'lab':.36,'tank':.9,'body':.8,'borg':.8},prior=history['prior'],
            trust={'lab':.95,'body':.92,'drive':.87,'borg':.85,'tank':.93},march=drive,bias={})
        export(name,opt,controller='strategy.js',parent='quick2')
if __name__=='__main__':init()
