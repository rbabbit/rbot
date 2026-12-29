"""Learn across legal research paths, using the engine's prerequisite graph and unit statistics."""
from population import *
import functools
MP=Path('//wsl.localhost/Ubuntu-24.04/home/punkech/tmp.wy37k6CV7e/data/mp.wz')
model=read(OUT/'round2/model.json')
assert sha(MP)==model['stats_sha256']
with zipfile.ZipFile(MP) as z:
    research=json.loads(z.read('stats/research.json'))
    weapons=json.loads(z.read('stats/weapons.json'))
heads=model['heads']
def family(gun):
    return weapons.get(gun,{}).get('weaponSubClass')
unlocks={k:t for t,r in research.items() for k in r.get('resultComponents',[]) if k in weapons}
@functools.cache
def ancestors(tech):
    result=set()
    for req in research[tech].get('requiredResearch',[]):
        result.add(req)
        result.update(ancestors(req))
    return result
def specialise(a,groups,weight=1.):
    # Assign positive logits to a family, its corresponding engine upgrades and prerequisites.
    # Other topics and units remain legal with nonzero probability.
    lab=a['prior']['lab']
    for topic in list(lab):
        if any(x.get('class')=='Weapon' for x in research[topic].get('results',[])) or topic in unlocks.values():
            lab[topic]*=.32
    for h in ('tank','borg'):
        for gun in a['prior'][h]:a['prior'][h][gun]*=.54
        for gun in heads[h]:
            w=groups.get(family(gun),0)*weight
            if w<=0 or gun not in unlocks: continue
            tech=unlocks[gun]
            depth=len(ancestors(tech))
            a['prior'][h][gun]=w*(7+min(6,depth*.38))
    for tech,r in research.items():
        matching=[groups.get(family(x),0) for x in r.get('resultComponents',[]) if x in heads['tank'] or x in heads['borg']]
        upgrades=[groups.get(v.get('filterValue'),0) for v in r.get('results',[]) if v.get('class')=='Weapon' and v.get('filterParameter')=='ImpactClass']
        score=max([0,*matching,*upgrades])*weight
        if not score:continue
        value=(16.5-min(4,len(ancestors(tech))*.23))*score
        lab[tech]=max(lab.get(tech,0),value)
        for req in ancestors(tech):
            lab[req]=max(lab.get(req,0),value-2.)
    a['families']=groups
    return a

def trial(name,groups):
    a=traits('volley')
    a['bias']={'build':{'wait':8},'body':{'Body2SUP':4}}
    a.update(engage=4,reach=4,keep=7,settle=2,scout=4,repair=-3,focus=5,center=1.4)
    a['trust'].update(tank=.95,borg=.95,lab=.98)
    save(name,'volley',specialise(a,groups))
if __name__=='__main__':
    for name in sys.argv[1:]:
        trial(name,{name.replace('_',' ').upper():1.})
