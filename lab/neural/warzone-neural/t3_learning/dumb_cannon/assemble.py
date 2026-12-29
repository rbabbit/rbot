"""Thin integration. Leave Dumbot's individual orders, templates and support units intact."""
from match import HERE,ROOT,ar,original,package,play
import sys,json
BRAIN=HERE.parent/'brain'
def assemble(trained=None):
    code=original()
    def patch(a,b):
        nonlocal code
        assert code.count(a)==1,a
        code=code.replace(a,b)
    patch('if(d.player===me)dump("UNIT@', 'if(d.player===me)dcMemory.unit(d.weapons.length?d.weapons[0].id:d.droidType);if(d.player===me)dump("UNIT@')
    patch('function dumbState()\n{','function dumbState()\n{\n    dcObserve();')
    patch('var headArg=argsort(weaponTeam,weapon=>distBetween(weapon,pos))','const dcMode=dcPlan(state);\n    var headArg=argsort(weaponTeam,weapon=>distBetween(weapon,pos))')
    for i in (0,1):patch(f'if (state=={i}) weaponTeam.forEach',f'if (dcMode=={i}) weaponTeam.forEach')
    patch('pursueResearch(lab,min(research,i=>goodResearch2(i.id)).id)','dcResearch(lab,research)')
    patch('return buildDroid(factory,name,body,prop,0,0,weap,weap)','return dcTank(factory,name,body,prop,weap)')
    patch('''if (w.includes("Hvywpn"))return buildDroid(factoryCyborg,w,"CyborgHeavyBody",'CyborgLegs',0,0,w)
    return buildDroid(factoryCyborg,w,"CyborgLightBody",'CyborgLegs',0,0,w)''','return dcBorg(factoryCyborg,w)')
    base=ar.read(ROOT.parent/'brain/candidate/model.json')['brain']
    dc=dict(catalog=base['catalog'],horizon=base['horizon'],heads=trained)
    add=(BRAIN/'perception.js').read_text()+'\n'+(HERE/'observe.js').read_text()
    if trained:add+='\n'+(HERE/'rank.js').read_text()
    package('updated' if trained else 'feedback','const DC='+json.dumps(dc,separators=(',',':'),allow_nan=False)+';\n'+code+'\n'+add)
if __name__=='__main__':
    if not (ROOT/'feedback/bot.wz').exists():assemble()
    play('feedback',int(sys.argv[1]))