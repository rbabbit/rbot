const assert=require('assert'),me=0,mapWidth=37,mapHeight=150,startPositions=[{x:22,y:16},{x:15,y:134}];
const TER_CLIFFFACE=8,TER_WATER=7,FACTORY=1,CYBORG_FACTORY=2,RESEARCH_LAB=3,DEFENSE=4,REPAIR_FACILITY=5,POWER_GEN=6,RESOURCE_EXTRACTOR=7,WALL=8,HQ=9;
const DROID_CONSTRUCT=3,STRUCTURE=10,DROID=11,BUILT=1,ENEMIES=-1;
const DORDER_BUILD=1,DORDER_HELPBUILD=2,DORDER_REPAIR=3,DORDER_DEMOLISH=4,DORDER_MOVE=5,DORDER_SCOUT=6,DORDER_ATTACK=7,DORDER_RTR=8,DORDER_STOP=9;
const types={A0ResourceExtractor:RESOURCE_EXTRACTOR,A0CyborgFactory:CYBORG_FACTORY,A0LightFactory:FACTORY,A0ResearchFacility:RESEARCH_LAB,A0PowerGenerator:POWER_GEN,A0CommandCentre:HQ,A0HardcreteMk1Wall:WALL,A0HardcreteMk1Gate:WALL,A0RepairCentre3:REPAIR_FACILITY,WallTower02:DEFENSE};
const posts=fixture.buildings.map(s=>({...s,player:me,status:BUILT,stattype:types[s.key],health:100,modules:2}));
const trucks=fixture.trucks.map(d=>({...d,droidType:DROID_CONSTRUCT,order:0,weapons:[],health:100}));
const logs=[],builtQueue=[],combatants=[],contacts=[],oil=[];
let gameTime=200,bank=5000;
const dump=s=>logs.push(s),enumDroid=()=>trucks.concat(combatants),enumStruct=(p,key)=>key?posts.filter(s=>s.key===key):posts,enumRange=()=>contacts;
const enumFeature=()=>oil,terrainType=(x,y)=>{assert(x>=0&&x<37&&y>=0&&y<150);return fixture.terrain[y*37+x]};
let producing=false;
const enumResearch=()=>Object.keys(inventory.tech).filter(k=>H.lab.includes(k)).slice(0,5).map(id=>({id,power:35}));
const pursueResearch=()=>true,getDroidLimit=()=>150;
const componentAvailable=k=>k==="Body1REC"||k==="wheeled01"||macro.initial.includes(k)||k==="Spade1Mk1";
const makeTemplate=()=>({cost:100}),buildDroid=()=>true;
const structureIdle=()=>producing,getDroidProduction=()=>null,playerPower=()=>bank,queuedPower=()=>0;
const isStructureAvailable=k=>[wallKey,gateKey,shopKey,oilKey,'WallTower02'].includes(k);
const structureCanFit=(k,x,y)=>!posts.some(p=>p.x===x&&p.y===y);
const droidCanReach=(d,x,y)=>dry(x,y);
function orderDroidBuild(d,o,key,x,y){
    assert.strictEqual(o,DORDER_BUILD);assert(isStructureAvailable(key));
    assert(!builtQueue.some(p=>p.x===x&&p.y===y));
    builtQueue.push({x,y,id:3000+logs.length,key,player:me,status:BUILT,stattype:types[key],health:100,range:key==='WallTower02'?960:0});
    return true;
}
function orderDroidLoc(d,o,x,y){d.order=o;return true;}
function orderDroidObj(d,o,e){if(o===DORDER_ATTACK)assert(contacts.includes(e));d.order=o;return true;}
function orderDroid(d,o){d.order=o;return true;}
function advanceTick(){
    gameTime+=1500;t3Tick();
    for(const s of builtQueue.splice(0)){posts.push(s);eventStructureBuilt(s);}
}
