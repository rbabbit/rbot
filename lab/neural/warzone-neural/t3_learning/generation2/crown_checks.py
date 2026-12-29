"""Exercise the actual package's branches with isolated inputs. No additional matches."""
from crown_final import *
def check_logic():
    with zipfile.ZipFile(PACKAGE) as z:code=z.read(JS).decode()
    assert code==candidate()
    proof=coverage(code)
    for option in ['RailGun1Mk1','Cyb-Wpn-Rail1','RailGun3Mk1','Laser4-PlasmaCannon','GuardTower-Rail1']:
        mutant=code.replace('"'+option+'"','"missing"')
        try: coverage(mutant)
        except AssertionError:pass
        else:raise AssertionError(option)
    # Extract the exact closure under test, injecting only observation / order adapters.
    model=code[code.index('const anti='):code.index('const superBorg=')]+code[code.index('const superBorg='):].split(';',1)[0]+';\n'
    model+=code[code.index('const FC='):code.index('// Full-base engineering')]
    model+=code[code.index('// Full-base engineering'):]
    harness='''
const assert=require('node:assert/strict');
const startPositions=[{x:18,y:14},{x:18,y:135}],me=0,enemy=1,mapHeight=150,mapWidth=37;
const FACTORY=1,CYBORG_FACTORY=2,RESEARCH_LAB=3,VTOL_FACTORY=4,REARM_PAD=5,DROID_CYBORG=6,DROID_WEAPON=7,DROID_REPAIR=8,DROID_SENSOR=9,DROID_CONSTRUCT=10,BUILT=11;
const home=startPositions[0],gameTime=350000,attackedByArtillery=0,TER_CLIFFFACE=0,TER_WATER=1;
const plant={id:42,modules:2,status:BUILT,x:17,y:19}, lab={id:1,status:BUILT}, worker={id:73,x:17,y:18};
const g2emit=()=>{}, structureIdle=()=>true, playerPower=()=>4000,queuedPower=()=>0;
let g2High=0,g2Low=0,test=new Set(),made=[],planned=[],goal='',units=[],blocked=false,factories=[plant],workers=[];
const getResearch=k=>({done:k!==goal}), g2study=(l,k)=>{planned.push(k);return true;};
const componentAvailable=(_,k)=>test.has(k)||['Body5REC','HalfTrack'].includes(k);
const g2make=(factory,weapon,...args)=>{made.push([factory.id,weapon,...args]);return true;};
const enumDroid=(side,type)=>side===1?[]:type===DROID_CONSTRUCT?workers:type===undefined?units:[];
const enumStruct=(side,type)=>type===FACTORY||type==="A0LightFactory"?factories:type===CYBORG_FACTORY?[{id:66,status:BUILT}]:type===RESEARCH_LAB?[lab]:[];
const getDroidLimit=()=>15,getStructureLimit=()=>5,truckBusy=()=>false,templateBody={VLIGHT:[]},templateProp={LIGHT:[]};
const isStructureAvailable=()=>true,structureCanFit=(k,x,y)=>!blocked||x!==4,terrainType=()=>2,droidCanReach=()=>true;
const g2avg=(a,f)=>a.reduce((v,d)=>v+f(d),0)/a.length;
let rescue=[];const g2order=(...a)=>{rescue.push(a.slice(1));return true;},orderDroidBuild=()=>{},DORDER_BUILD=4,pickStructLocation=(d,k,x,y)=>({x,y});
'''
    test='''
crew.released=true;
const ordered=[];
for(const weapon of [...expected.tanks,...expected.borgs]){
 made=[];test=new Set([weapon]);columnRox.produce();
 assert(made.some(a=>a[1]===weapon&&a.at(-1)===weapon),weapon);
 ordered.push(weapon);
}
function pick(list,high=0,army=0){
 test=new Set(list);g2High=high;made=[];units=Array.from({length:army},()=>({weapons:[{id:"Cannon4AUTOMk1"}],droidType:DROID_WEAPON}));
 columnRox.produce();return made[0]?.[1];
}
assert.equal(pick([...anti,...siege,...burst,...medium]),'RailGun3Mk1');
assert.equal(pick([...anti,...siege,...burst,...medium],1,40),'Laser4-PlasmaCannon');
assert.equal(pick([...burst,...medium],2),'Cannon6TwinAslt');
assert.equal(pick([...burst,...medium],0),'Cannon4AUTOMk1');
assert.equal(pick([...anti,...burst,...medium],0),'RailGun3Mk1');
assert.equal(pick([...superBorg]),'Cyb-Hvywpn-RailGunner');
crew.released=false;assert.equal(pick([...anti,...superBorg]),undefined);
for(const id of expected.topics.filter(k=>/RailGun|PlasmaCannon/.test(k))){
 planned=[];goal=id;columnRox.produce();assert(planned.includes(id),id);
}
crewSetup(factories,[worker]);
blocked=true;for(let i=0;i<5;++i)crewPlan([worker]);
assert(crew.line.length>0&&crew.line.every(p=>p.x!==4));
crew.line=[];blocked=false;crewPlan([worker]);assert.equal(crew.line.length,29);
workers=Array.from({length:14},()=>worker);crew.queued.add(42);made=[];crewProduction(factories,workers);
assert.equal(made.length,1);assert.equal(made[0][1],"Truck");
crew.queued.clear();factories=[];crewTick();assert.equal(rescue[0][2],"A0LightFactory");
console.log(JSON.stringify({isolatedFactoryChoices:ordered,missingOptionMutations:5,priorities:true,blockedSite:true,replacementTruck:true,lastFactory:true}));
'''
    proc=subprocess.run(['node','-'],input=harness+'\nconst expected='+json.dumps(proof)+';\n'+model+'\n'+test,
                        capture_output=True,encoding='utf8')
    if proc.returncode:raise RuntimeError(proc.stderr[-1100:])
    result=json.loads(proc.stdout)
    save(SERIES/'logic.json',result)
    return result
if __name__=='__main__':print(check_logic())
