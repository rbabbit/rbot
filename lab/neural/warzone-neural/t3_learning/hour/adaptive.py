"""Attach the game-stat graph to the neural policy. No family is locked or mandatory."""
from weapons import *
def graph():
    mapping={w:family(w) for w in heads['tank']+heads['borg'] if w in weapons}
    members={f:[w for w in mapping if mapping[w]==f] for f in set(mapping.values())}
    related={}
    for k,r in research.items():
        keys=set(r.get('resultComponents',[])).intersection(mapping)
        for v in r.get('results',[]):
            if v.get('class')=='Weapon' and v.get('filterParameter')=='ImpactClass':
                keys.update(members.get(v.get('filterValue'),[]))
        if keys:related[k]=sorted(keys)
    return dict(family=mapping,members=members,related=related)
def init():
    for name,rate in [('online',0.65),('explorer',.3)]:
        a=traits('volley')
        a['bias']={}
        a['trust'].update(tank=rate,borg=rate,lab=.78)
        a['temp'].update(tank=1.5,borg=1.5,lab=1.4)
        a.update(inertia=-1.75,mass=1.0,contact=-1.0,offset=-.43)
        a['bandit']=dict(**graph(),adapt=125,transfer=0,loss=.55,scale=260,shared=.45,study=1.4,model={})
        export(name,a,controller='adaptive.js',parent='volley')
if __name__=='__main__':init()
