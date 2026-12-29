"""Outcome-based evolution over residual policy weights. All generations use fresh games."""
from arena_hour import *
from export import export
from review import report
import random,math,copy
def fitness(row):
    s=row['score']
    # A verified result dominates the tie breakers. No points for waiting out the clock.
    native=report(Path(row['job']))
    a=native['playerData'][0]
    def share(w,l):return w/(w+l+1)
    return row['outcome']+.22*share(s['kills'],s['droidsLost'])+.28*share(a['recentPowerWon'],a['recentPowerLost'])+.19*min(1,s['structureKills']/65)
def metrics(name):
    data=rows(name)
    if len(data)<5: raise ValueError('Incomplete '+name)
    f=[fitness(r) for r in data]
    return dict(**summary(name),mean=statistics.mean(f),rank=statistics.mean(f)-.35*statistics.stdev(f)/math.sqrt(len(f)))
def traits(name):
    a=read(HOUR/name/'params.json')['traits']
    for k in ['settle','wounded','distance','far','reserve','idleBorg','idleTank','offset','mass','contact','inertia']:
        a.setdefault(k,0.)
    return a
def save(name,parent,a):
    export(name,a,controller='evolve.js',parent=parent)
def first():
    for name,parent in [('salvo','arc'),('lance','volley')]:
        a=traits(parent)
        a.update(interval=18000,settle=1.,inertia=-1.8,offset=-.55,mass=1.35,contact=-.75,reach=5,engage=2,keep=8,
                 distance=-1,far=3,repair=-3,focus=5,center=1.8,scout=5)
        a['bias']['build']['wait']=10
        a['bias']['body']['Body2SUP']=6
        if name=='salvo':
            a['bias']['borg']={'Cyb-Wpn-Grenade':8}
            a['bias']['tank'].update({'Mortar1Mk1':9,'Mortar3ROTARYMk1':12,'Rocket-MRL':4.5})
        else:
            a['bias']['tank'].update({'Rocket-LtA-T':4,'Rocket-HvyA-T':12,'Rocket-Pod':2})
            a['bias']['lab']={'R-Wpn-Rocket-ROF01':2,'R-Wpn-Rocket-Damage03':2,'R-Wpn-Rocket01-LtAT':3}
            a['bias']['borg']={'CyborgRocket':6}
        save(name,parent,a)
if __name__=='__main__':first()
