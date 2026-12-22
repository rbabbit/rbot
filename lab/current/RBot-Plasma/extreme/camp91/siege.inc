// A fortified line must persist in contact. Remember static emplacements
// briefly across fog, forget mobile AA quickly and remove observed deaths.
const sightings=new Map();
let siege=false,aaLock=false,firstLine=0,probeDue=215000,probe=0,probeLane=0,probeUntil=0;
let aircraftLosses=[],pushCamp=false,replaceAt=0;
function watchCamp(units,contacts){
 for(const e of contacts){
  const fixed=e.type===STRUCTURE;
  const aa=e.canHitAir&&!e.canHitGround;
  if(aa||fixed&&e.stattype===DEFENSE&&e.canHitGround)
   sightings.set(e.id,{aa,fixed,x:e.x,y:e.y,at:gameTime});
 }
 let aa=0,line=0;
 for(const [id,s] of sightings){
  if(gameTime-s.at>(s.fixed?75000:12000)){sightings.delete(id);continue}
  if(s.aa)aa++;
  else if(depth(s)>span*.34)line++;
 }
 aircraftLosses=aircraftLosses.filter(t=>gameTime-t<9000);
 if(line<6)firstLine=0;else if(!firstLine)firstLine=gameTime;
 const heavy=failedFlights>=2||aa>=5||aircraftLosses.length>=6;
 if(heavy&&!aaLock){
  aaLock=true;
  debug("AA_LOCK "+[gameTime,aa,aircraftLosses.length,phase,built(FACTORY).length]);
 }
 if(!siege&&(heavy||firstLine&&gameTime-firstLine>=12000)){
  siege=true;phase=0;probe=0;
  for(const d of units){
   if(d.order===DORDER_DEMOLISH)orderDroid(d,DORDER_STOP);
   if(d.isVTOL)orderDroid(d,DORDER_RTB);
  }
  debug("SIEGE "+[gameTime,line,aa,aircraftLosses.length]);
 }
 if(siege)return;
 if(gameTime>=probeDue&&gameTime-lastPressure>80000){
  const d=units.find(d=>!d.isVTOL&&guns(d)&&d.canHitGround&&d.health>80&&!plasmaUnit(d)&&!indirect(d));
  if(d){
   probe=d.id;probeUntil=gameTime+43000;probeDue=gameTime+52000;
   const p=tile(span*.81,[-7,7,0][probeLane++%3]);
   move(d,p);
  }
 }
 if(gameTime>probeUntil)probe=0;
}
const siegeTech=["R-Wpn-Mortar01Lt","R-Wpn-Mortar3","R-Struc-Research-Upgrade03","R-Wpn-Mortar-Damage03","R-Wpn-Mortar-ROF02","R-Wpn-Cannon4AMk1","R-Wpn-HowitzerMk1","R-Wpn-Mortar-Acc02","R-Vehicle-Metals03","R-Struc-Research-Upgrade05","R-Wpn-Mortar-Damage05","R-Wpn-Mortar-ROF03","R-Wpn-Howitzer03-Rot","R-Wpn-Howitzer-Damage03","R-Wpn-Howitzer-ROF03","R-Wpn-PlasmaCannon","R-Wpn-Cannon6TwinAslt"];
const shell=d=>guns(d)&&/^(Mortar|Howitzer)/.test(d.weapons[0].id);
function groundBuild(units,funds){
 const plants=built(FACTORY);
 let workers=units.filter(d=>d.droidType===DROID_CONSTRUCT).length;
 if(workers<4&&gameTime>=nextTruck){
  const b=built(CYBORG_FACTORY).find(structureIdle);
  if(b&&componentAvailable("CyborgSpade")&&buildDroid(b,"Engineer","CyborgLightBody","CyborgLegs",0,0,"CyborgSpade"))nextTruck=gameTime+8000;
 }
 const gun=weapons().find(w=>componentAvailable(w));
 const artillery=["Howitzer03-Rot","Howitzer105Mk1","Mortar3ROTARYMk1","Mortar1Mk1"].find(w=>componentAvailable(w));
 let n=units.filter(shell).length;
 let total=units.filter(d=>guns(d)&&!d.isVTOL).length;
 if((units.length>=137||units.some(d=>d.isVTOL))&&gameTime>=replaceAt&&plants.length){
  const pool=units.filter(d=>d.order!==DORDER_RECYCLE&&(d.isVTOL||units.length>=137&&guns(d)&&(gun!=="Cannon1Mk1"&&d.weapons[0].id==="Cannon1Mk1"||artillery&&artillery.startsWith("Howitzer")&&indirect(d))));
  for(const d of pool.slice(0,4))orderDroid(d,DORDER_RECYCLE);
  replaceAt=gameTime+6000;
 }
 for(const f of plants.filter(structureIdle)){
  if(funds<125||!componentAvailable("HalfTrack")||!componentAvailable("Body5REC"))break;
  if(workers<3&&gameTime>=nextTruck&&buildDroid(f,"Builder","Body5REC","HalfTrack",0,0,"Spade1Mk1")){nextTruck=gameTime+8000;workers++;continue}
  const support=artillery&&n<Math.max(24,total*.46);
  const w=support?artillery:componentAvailable(plasmaGun)?plasmaGun:gun;
  const body=componentAvailable("Body11ABT")&&w!=="Cannon1Mk1"&&!support?"Body11ABT":"Body5REC";
  if(w&&buildDroid(f,"Siege "+w,body,"HalfTrack",0,0,w)){
   total++;if(support)n++;funds-=240;
  }
 }
}
function fightCamp(units,foes){
 const army=units.filter(d=>!d.isVTOL&&guns(d)&&d.canHitGround&&d.order!==DORDER_RECYCLE);
 sample5(army,foes.filter(guns));
 const n=army.filter(shell).length;
 if(!pushCamp&&((n>=23&&army.length>=82)||army.length>=129||gameTime>900000)){
  pushCamp=true;debug("BREACH "+[gameTime,n,army.length]);
 }
 if(gameTime%60000<500)debug("GROUND "+[gameTime,built(FACTORY).length,n,army.length,units.filter(d=>d.isVTOL).length,foes.length,killed,losses]);
 const bays=built(repairBay).length;
 const leading=army.filter(d=>!shell(d)&&d.order!==DORDER_RTR).map(depth).sort((a,b)=>b-a);
 const front=leading[Math.floor(leading.length*.2)]||20;
 const fire={},threats=foes.filter(e=>depth(e)<28&&guns(e));
 for(const d of army){
  if(bays&&!plasmaUnit(d)&&d.health<40){if(d.order!==DORDER_RTR)orderDroid(d,DORDER_RTR);continue}
  if(d.order===DORDER_RTR&&d.health<96)continue;
  const back=shell(d),range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  let target=null,best=Infinity;
  for(const e of foes){
   const r=distance(d,e);
   if(r>range+.2||back&&r<3)continue;
   const score=r*.35+(fire[e.id]||0)*1.1+e.health*.03+(e.type===STRUCTURE?(back?-3:2):0)+(guns(e)?0:5);
   if(score<best){best=score;target=e}
  }
  if(target){
   fire[target.id]=(fire[target.id]||0)+1;
   orderDroidObj(d,DORDER_ATTACK,target);
   continue;
  }
  const closest=nearest(threats.length?threats:foes,d);
  const p=threats.length?closest:!pushCamp?tile(34+d.id%4,d.id%21-10):
   back&&front<span-8?tile(Math.max(29,front-6),d.id%21-10):closest||tile(span,d.id%21-10);
  if(closest&&p===closest)orderDroidObj(d,DORDER_ATTACK,closest);
  else if(distance(d,p)>2.5&&d.order!==DORDER_MOVE)move(d,p);
 }
}
// The air factories share the original 3x3 production footprints.
// Free one at a time, giving reconstruction priority over further demolition.
function reclaimGround(idle){
 if(!idle.length||!blueprint[0]||!built(FACTORY).length&&enumStruct(me,FACTORY).length)return;
 const air=enumStruct(me,airPlant).filter(f=>blueprint[0].some(p=>p.x===f.x&&p.y===f.y));
 if(!air.length||enumDroid(me,DROID_CONSTRUCT).some(d=>d.order===DORDER_DEMOLISH))return;
 if(air.length+built(FACTORY).length<blueprint[0].length&&built(FACTORY).length)return;
 const d=nearest(idle,air[0]);
 if(orderDroidObj(d,DORDER_DEMOLISH,air[0]))idle.splice(idle.indexOf(d),1);
}
// Probe one lane with one aircraft while the strike force is assembling.
// Two consecutive early losses warrant cancelling the mass raid even if
// fog or weapon range prevented identifying the emplacements themselves.
let scoutPlane=0,scoutDue=0,scoutDepart=0,failedFlights=0,laneIndex=0;
function checkCorridor(armed){
 if(phase!==2||raid)return;
 const plane=armed.find(d=>d.id===scoutPlane);
 if(plane){
  if(depth(plane)>span*.8||gameTime-scoutDepart>35000){
   orderDroid(plane,DORDER_RTB);
   scoutPlane=0;failedFlights=0;
  }
 }else if(!scoutPlane&&armed.length>=4&&gameTime>=scoutDue&&armed.length<99){
  const p=tile(span*.88,[-6,6,0][laneIndex++%3]);
  if(orderDroidLoc(armed[0],DORDER_MOVE,p.x,p.y)){
   scoutPlane=armed[0].id;scoutDepart=gameTime;scoutDue=gameTime+105000;
   debug("AIR_PROBE "+[gameTime,scoutPlane,armed.length]);
  }
 }
}
