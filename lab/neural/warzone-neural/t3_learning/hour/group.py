"""Fit a recurrent team objective using t3-bot's own recorded advances."""
from arena_hour import *
from export import export
import numpy as np
def fit():
    x=[];y=[];lines=[]
    for row in rows('control'):
        job=Path(row['job'])
        raw=(job/'engine.log').read_text()
        pushing={a['seq']:a['pushing'] for a in [json.loads(s) for s in raw.splitlines() if s.startswith('LAB_ACK@') for s in [s.split('@')[1]]]}
        prev=0
        for line in (job/'rbot3.0.log').read_text().splitlines():
            if not line.startswith('WZMP1@'): continue
            a=json.loads(line.partition('@')[2])
            f=a['frame']
            v=1 if pushing[f['seq']] else -1
            x.append([1,f['units']/150,f['enemies']/150,f['spread']/50,f['health']/100,prev,f['time']/1800000])
            y.append(v)
            if v<0:lines.append((a['actual'][1]-f['home'][1])/(f['goal'][1]-f['home'][1]))
            prev=v
    xx=np.asarray(x)
    w=np.linalg.solve(xx.T@xx+np.eye(7)*1.,xx.T@np.asarray(y)*3)
    print('Formation fit',w,statistics.median(lines),len(y),sum(i>0 for i in y))
    return w.tolist(),statistics.median(lines)

def init():
    plan,rally=fit()
    for name,focus in [('formation',3),('volley',5)]:
        a=read(HOUR/'economy/params.json')['traits']
        a.pop('march')
        a.update(plan=plan,rally=rally,focus=focus,center=2,engage=3,reach=0,keep=7,repair=-2,
                 scout=4,advance=1,aim=[0.]*11)
        if name=='volley':
            # Initial perturbation toward the longer-range weapons seen in successful games.
            a['aim'][10]=-5
            a['bias']={'tank':{'Rocket-MRL':4,'Rocket-MRL-Hvy':10,'Rocket-HvyA-T':7},
                       'body':{'Body2SUP':4},'build':{'wait':5}}
            a['engage']=6
        export(name,a,controller='group.js',parent='economy')
if __name__=='__main__':init()
