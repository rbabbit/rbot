"""Play the frozen T3 Generation 2 policy with cannon equipment against stock BFC Trainer Rox."""
from verify import *
from run import frozen_hashes

PREVIOUS=ROOT/'generation2-cannon'
OUT=ROOT/'generation2-cannon-repair'
BASE=RUN/'delivery/T3-Generation-2.wz'
MP=Path(os.getenv('WZ_MP','//wsl.localhost/Ubuntu-24.04/home/punkech/tmp.wy37k6CV7e/data/mp.wz'))
TANK=['Cannon6TwinAslt','Cannon375mmMk1','Cannon5VulcanMk1','Cannon4AUTOMk1','Cannon2A-TMk1','Cannon1Mk1']
BORG=['Cyb-Hvywpn-HPV','Cyb-Hvywpn-Acannon','Cyb-Hvywpn-Mcannon','CyborgCannon']

def baseline():
    check()
    lock=read(RUN/'evaluation/lock.json')
    assert frozen_hashes()==lock['training'] and sha(BASE)==lock['candidate']==sha(RUN/'candidate/bot.wz')
    with zipfile.ZipFile(BASE) as z:
        js=z.read('multiplay/skirmish/rbot3.js').decode()
    assert js==compile_js(read(TRAIN/'g3.json'),'full',False,False)
    return js

def cannon_tree():
    with zipfile.ZipFile(MP) as z:
        topics=json.loads(z.read('stats/research.json'))
        weapons=json.loads(z.read('stats/weapons.json'))
    priorities={}
    def visit(k,priority):
        if priorities.get(k,0)>=priority:return
        priorities[k]=priority
        for pre in topics[k].get('requiredResearch',[]):visit(pre,priority)
    # Only the native engine's presently available topics may be requested.
    for k in topics:
        if k.startswith('R-Wpn-Cannon'):
            visit(k,10000 if '-' not in k[len('R-Wpn-Cannon'):] else 1000)
    for k in ('R-Cyborg-Hvywpn-Mcannon','R-Cyborg-Hvywpn-HPV','R-Cyborg-Hvywpn-Acannon'):
        visit(k,1000)
    visit('R-Wpn-Cannon1Mk1',1000000)
    # The cannon chain ranks above the base bot's 500-point repair priority.
    # Give the one-time facility unlock a lab before the long upgrade chains.
    assert 'A0RepairCentre3' in topics['R-Struc-RepairFacility']['resultStructures']
    visit('R-Struc-RepairFacility',100000)
    unlocked={w for k in priorities for w in topics[k].get('resultComponents',[])}
    assert set(TANK+BORG)<=unlocked & set(weapons)
    return priorities

def convert(js):
    # No scenario changes, exploration, model update or opponent modifications.
    tree=cannon_tree()
    start=js.index('var dumbSchema =')
    end=js.index('\n;',start)
    js=js[:start]+'const dumbSchema = SCHEMA_CANNON\n'+js[end:]
    for name,items in [('templateWeapon',TANK),('cyborgWeapon',BORG+['CyborgChaingun'])]:
        pos=js.index('CANNON:[',js.index('const '+name))
        stop=js.index(']',pos)+1
        js=js[:pos]+'CANNON:'+json.dumps(items)+js[stop:]
    js=edit(js,'if (!componentAvailable(undefined,"Cannon375mmMk1") && Math.random()<.25) w="CyborgFlamer01"','')
    # Keep utilities, sensors and air defence. Do not switch into the EMP mortar branch.
    js=edit(js,'if (componentAvailable(undefined,"Body10MBT") && componentAvailable(undefined,"RailGun3Mk1"))return',
            'if (dumbSchema!==SCHEMA_CANNON && componentAvailable(undefined,"Body10MBT") && componentAvailable(undefined,"RailGun3Mk1"))return')
    start=js.index('    const EMP_MORTAR_LIMIT')
    end=js.index('    //Truck',start)
    js=js[:start]+js[end:]
    # Remove only weapon-specific priorities. Facility and economy entries
    # can occur between two weapon entries in the original table.
    start=js.index('const researches = {')
    end=js.index('\n}',start)
    table=re.sub(r'^\s*"(?:R-Wpn-(?:Rocket|Missile|Laser01|MdArtMissile)|R-Cyborg-Hvywpn-(?:TK|A-T))[^"]*":.*$',
                 '',js[start:end],flags=re.M)
    assert '"R-Struc-RepairFacility": 500' in table
    js=js[:start]+table+js[end:]
    js=edit(js,'    "R-Wpn-MortarEMP": 1000000, //emp mortar','')
    js=edit(js,'name: "i got scourge"','name: "twin assault cannon available"')
    # The economy event and formation spread both key off the top weapon.
    assert js.count('getResearch("R-Wpn-Missile2A-T", me).done')==2
    js=js.replace('getResearch("R-Wpn-Missile2A-T", me).done','getResearch("R-Wpn-Cannon6TwinAslt", me).done')
    js=edit(js,'"R-Comp-CommandTurret02": 100, //for emp mortar','')
    js=edit(js,'//cobra for emp mortar','//cobra')
    start=js.index('function g2priority(k)')
    end=js.index('function g2mode(',start)
    js=js[:start]+'const cannonTree='+json.dumps(tree,sort_keys=True)+';\n'+'''
function g2priority(k){
    const p=Math.max(researches[k]||1,cannonTree[k]||1);
    if(g2High===0&&/Cannon-Damage|Cannon[23]Mk1|Metals/.test(k))return p*2.5;
    if(g2High===1&&/Cannon4A|Cannon-Accuracy|Sensor|Cannon-ROF/.test(k))return p*3;
    return p;
}
// Record completed builds independently of the per-tick queue counters.
function eventDroidBuilt(d,f){
    if(d.player===me)g2emit("BUILT",[gameTime,d.id,f?f.id:null,d.weapons.map(w=>w.id),d.body,d.propulsion]);
}
function eventResearched(r,lab,player){
    if(player===me&&gameTime>100)g2emit("FINISHED",[gameTime,r.id]);
}
'''+js[end:]
    observer=(HERE/'repair_observer.js').read_text(encoding='utf8')
    return edit(js,'    const input=[gameTime,x,high,low,totals,state,',
                '    observeFacilities(own);\n    const input=[gameTime,x,high,low,totals,state,')+'\n'+observer

def build():
    base=baseline()
    js=convert(base)
    assert js.splitlines()[0]==base.splitlines()[0]
    assert js[js.index('function g2mode('):].startswith(base[base.index('function g2mode('):])
    OUT.mkdir(exist_ok=True)
    src=OUT/'rbot3.js'
    src.write_text(js,encoding='utf8',newline='\n')
    subprocess.run(['node','--check',str(src)],check=True)
    p=OUT/'T3-Cannon-Repair.wz'
    if not p.exists():
        with zipfile.ZipFile(p,'x',zipfile.ZIP_DEFLATED) as z:
            z.writestr('multiplay/skirmish/rbot3.js',js)
            z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'T3 Cannon Repair','js':'rbot3.js'}}))
    with zipfile.ZipFile(p) as z:
        assert not z.testzip() and z.read('multiplay/skirmish/rbot3.js')==src.read_bytes()
    print('Frozen parent',sha(BASE),'Cannon',sha(p),flush=True)
    return p

if __name__=='__main__':
    bot=build()
    if sys.argv[1:]==['play']:
        row=game(OUT,1,bot,'original')
        print(row)
