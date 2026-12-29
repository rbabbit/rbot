"""Seed legal, soft perturbations of our own policy for comparison and evolution."""
from arena_hour import *
from export import export

def variant(parent,name,changes=None,**traits):
    a=read(HOUR/parent/'params.json')['traits']
    for h,v in (changes or {}).items():
        a['bias'].setdefault(h,{}).update(v)
    a.update(traits)
    export(name,a,parent=parent,controller='group.js')

if __name__=='__main__':
    # These are starting logits, never overrides or mandatory designs.
    variant('volley','arc',
        {'tank':{'Mortar1Mk1':11,'Mortar3ROTARYMk1':14,'Mortar2Mk1':10},
         'lab':{'R-Wpn-Mortar01Lt':18,'R-Wpn-Mortar-Damage01':16,'R-Wpn-Mortar-Damage02':15,'R-Wpn-Mortar3':14,'R-Wpn-Mortar-Acc01':12},
         'build':{'wait':9}},engage=2,reach=7,scout=2,keep=9,center=.7,aim=[0,0,0,0,0,0,0,0,1,-4,-7])
    variant('volley','screen',
        {'tank':{'Rocket-Pod':1,'Rocket-MRL':3,'Rocket-LtA-T':3},
         'body':{'Body2SUP':5},'build':{'wait':8}},
         engage=-4,reach=10,keep=11,scout=4,repair=-6,focus=7,center=1.5,aim=[0,0,0,0,0,0,0,0,1,-4,-7])
