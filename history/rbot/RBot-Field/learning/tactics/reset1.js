const options=[[0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 0, 2], [0, 0, 1, 0], [0, 0, 1, 1], [0, 0, 1, 2], [0, 0, 2, 0], [0, 0, 2, 1], [0, 0, 2, 2], [0, 1, 0, 0], [0, 1, 0, 1], [0, 1, 0, 2], [0, 1, 1, 0], [0, 1, 1, 1], [0, 1, 1, 2], [0, 1, 2, 0], [0, 1, 2, 1], [0, 1, 2, 2], [0, 2, 0, 0], [0, 2, 0, 1], [0, 2, 0, 2], [0, 2, 1, 0], [0, 2, 1, 1], [0, 2, 1, 2], [0, 2, 2, 0], [0, 2, 2, 1], [0, 2, 2, 2], [1, 0, 0, 0], [1, 0, 0, 1], [1, 0, 0, 2], [1, 0, 1, 0], [1, 0, 1, 1], [1, 0, 1, 2], [1, 0, 2, 0], [1, 0, 2, 1], [1, 0, 2, 2], [1, 1, 0, 0], [1, 1, 0, 1], [1, 1, 0, 2], [1, 1, 1, 0], [1, 1, 1, 1], [1, 1, 1, 2], [1, 1, 2, 0], [1, 1, 2, 1], [1, 1, 2, 2], [1, 2, 0, 0], [1, 2, 0, 1], [1, 2, 0, 2], [1, 2, 1, 0], [1, 2, 1, 1], [1, 2, 1, 2], [1, 2, 2, 0], [1, 2, 2, 1], [1, 2, 2, 2], [2, 0, 0, 0], [2, 0, 0, 1], [2, 0, 0, 2], [2, 0, 1, 0], [2, 0, 1, 1], [2, 0, 1, 2], [2, 0, 2, 0], [2, 0, 2, 1], [2, 0, 2, 2], [2, 1, 0, 0], [2, 1, 0, 1], [2, 1, 0, 2], [2, 1, 1, 0], [2, 1, 1, 1], [2, 1, 1, 2], [2, 1, 2, 0], [2, 1, 2, 1], [2, 1, 2, 2], [2, 2, 0, 0], [2, 2, 0, 1], [2, 2, 0, 2], [2, 2, 1, 0], [2, 2, 1, 1], [2, 2, 1, 2], [2, 2, 2, 0], [2, 2, 2, 1], [2, 2, 2, 2]],params=[[0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5], [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5], [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5], [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5], [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5]],explore=-1;
// Condition choices on contacts detected by our own units.
let mix=1,tech=0,posture=0,caution=1,chosen=false;
let pressureHistory=0,thermalSeen=0,rocketsSeen=0;
const withdrawUntil={},regroupAt={};
let fallbacks=0,commands=0,researchOrders=0;
function decide(army,enemies,planes){
 if(chosen)return;
 const seen=enemies.filter(e=>e.type===DROID);
 for(const e of seen){
  const w=e.weapons[0].id;
  if(/Flam|Thermite/i.test(w))thermalSeen=1;
  if(/Rocket|Lancer/i.test(w))rocketsSeen=1;
 }
 pressureHistory=Math.max(pressureHistory,seen.length);
 if(gameTime<295000)return;
 // Bucket by observed pressure, never by the opponent's name.
 const context=thermalSeen?0:rocketsSeen?1:pressureHistory>0||lastPressure>0?2:scouted?3:4;
 const x=[thermalSeen,rocketsSeen,pressureHistory,Number(scouted),army.length];
 const values=params[context];
 const policy=explore>=0?explore:values.indexOf(Math.max(...values));
 [mix,tech,posture,caution]=options[policy];
 debug("LEARN "+JSON.stringify({x,context,policy,actions:options[policy],time:gameTime}));
 chosen=true;
}
function researchList(){
 if(!chosen)return opening;
 return priorities[tech];
}
function fallback(d,gap,range,near,retreatLane){
 if(!chosen||!near||depth(d)<11||gap>range+1)return false;
 const contact=gap<range-[4.5,2.5,1][caution];
 const low=d.health<[20,49,76][caution];
 if(regroupAt[d.id]>gameTime&&withdrawUntil[d.id]<=gameTime)return false;
 if(!contact&&!low&&!(withdrawUntil[d.id]>gameTime))return false;
 if(!(withdrawUntil[d.id]>gameTime)){
  withdrawUntil[d.id]=gameTime+[900,1700,2900][caution];
  regroupAt[d.id]=withdrawUntil[d.id]+2200;fallbacks++;
 }
 const p=tile(depth(d)-[3,4,6][caution],across(d)*.85+retreatLane*.15);
 if(!droidCanReach(d,p.x,p.y))return false;
 if(orderDroidLoc(d,DORDER_MOVE,p.x,p.y)){commands++;return true;}
 return false;
}
function record(){
 const army=enumDroid(me).filter(guns);
 const dr=army.filter(d=>d.droidType===DROID_CYBORG);
 const avg=Math.round(army.reduce((a,d)=>a+depth(d),0)/Math.max(1,army.length));
 debug("FIELD "+[gameTime,army.length,dr.length,avg,fallbacks,commands,researchOrders,army.filter(d=>d.weapons[0].id==="Cannon4AUTOMk1").length].join(" "));
}
setTimer("record",15000);
// RBot Aggressive | Warzone 2100 4.7.0 | high-oil, T1, full-base 1v1
// Only plain values and IDs survive a decision tick. No engine objects are retained.
const home=startPositions[me], goal=startPositions[1-me];
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const span=Math.max(1,distance(home,goal));
const ux=(goal.x-home.x)/span, uy=(goal.y-home.y)/span;
const depth=p=>(p.x-home.x)*ux+(p.y-home.y)*uy;
const across=p=>(p.y-home.y)*ux-(p.x-home.x)*uy;
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
function tile(f,s){
 return {x:clamp(Math.round(home.x+ux*f-uy*s),2,mapWidth-3),
         y:clamp(Math.round(home.y+uy*f+ux*s),2,mapHeight-3)};
}
function nearest(list,p){
 let found=null, min=Infinity;
 for(const x of list){const d=(x.x-p.x)**2+(x.y-p.y)**2;if(d<min){min=d;found=x;}}
 return found;
}
const built=k=>enumStruct(me,k).filter(s=>s.status===BUILT);
const spare=()=>playerPower(me)-queuedPower(me);
const guns=d=>d.weapons&&d.weapons.length>0;
const visible=()=>enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
 .filter(x=>x.type===STRUCTURE||(x.type===DROID&&!x.isVTOL));


// Scout both lanes before committing reserves. Falling back to defence is
// important when a quiet opening turns into a delayed ground push.
let lastPressure=0, lastAir=-1000000, campSeen=false, scouted=false;
let scouts=[], nextRecon=230000, airCount=0;
const flak="AAGun2Mk1", site="AASite-QuadBof";
const isFlak=d=>guns(d)&&d.weapons[0].id===flak;
function quiet(){return gameTime>=340000&&gameTime-lastPressure>180000;}
function airRisk(){return gameTime-lastAir<180000||campSeen||quiet();}
function recon(all,ground,air){
 if(ground.some(e=>e.type===DROID&&guns(e)&&depth(e)<span*.58))lastPressure=gameTime;
 if(air.length||ground.some(e=>e.type===STRUCTURE&&[VTOL_FACTORY,REARM_PAD].includes(e.stattype))){
  campSeen=true;lastAir=gameTime;
 }
 airCount=air.length;
 if(released){scouts=[];return;}
 if(gameTime>=nextRecon&&gameTime-lastPressure>170000&&!campSeen&&!scouted){
  scouts=all.filter(d=>guns(d)&&d.canHitGround&&d.order!==DORDER_RECYCLE).slice(0,4).map(d=>d.id);
  nextRecon=gameTime+100000;
 }
 for(const d of all){
  const i=scouts.indexOf(d.id);
  if(i<0)continue;
  if(depth(d)>span*.60)scouted=true;
  const p=tile(span-6,[-11,11,-5,5][i]);
  if(d.order!==DORDER_MOVE&&distance(d,p)>3)move(d,p);
 }
}
// Keep three flak vehicles at home and escort both sides of the column.
function cover(aa,planes,line){
 const lead=line.length?line.map(depth).sort((a,b)=>b-a)[Math.floor(line.length*.25)]:15;
 for(let i=0;i<aa.length;i++){
  const d=aa[i];
  const target=nearest(planes,d);
  if(target&&distance(d,target)<=11.8){
   if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,target);
   continue;
  }
  const forward=i>=3&&released;
  if(forward&&(d.y-wallY)*uy<2&&lead>27){
   move(d,{x:d.x<18?7:29,y:wallY+Math.sign(uy)*5});continue;
  }
  const row=forward?Math.max(15,Math.min(span-6,lead-4)):i<3?6:16;
  move(d,tile(row,(i%5-2)*5));
 }
}
function defendSky(idle){
 if(!campSeen||!isStructureAvailable(site,me)||spare()<280)return;
 const cells=enumStruct(me,site);
 for(let i=cells.length;i<Math.min(12,cells.length+2)&&idle.length;i++){
  const p={x:6+((i*3)%4)*8,y:home.y+Math.sign(uy)*(18-5*Math.floor(i/4))};
  const d=nearest(idle,p);
  const loc=pickStructLocation(d,site,p.x,p.y);
  if(loc&&distance(loc,p)<7&&orderDroidBuild(d,DORDER_BUILD,site,loc.x,loc.y))idle.splice(idle.indexOf(d),1);
 }
}

const opening=["R-Vehicle-Prop-Halftracks", "R-Vehicle-Body05", "R-Cyborg-Metals01", "R-Defense-HardcreteGate", "R-Defense-WallTower02", "R-Struc-Research-Upgrade02", "R-Struc-Factory-Upgrade01", "R-Wpn-Cannon4AMk1", "R-Wpn-Cannon-Damage03", "R-Struc-Factory-Upgrade03", "R-Vehicle-Metals02", "R-Cyborg-Metals02", "R-Struc-Research-Upgrade04"];
const researchPlan=["R-Vehicle-Prop-Halftracks","R-Vehicle-Body05","R-Cyborg-Metals01","R-Defense-HardcreteGate","R-Defense-WallTower02","R-Struc-Factory-Upgrade01","R-Struc-Research-Upgrade02","R-Wpn-Cannon-Damage02","R-Cyborg-Metals02","R-Defense-WallUpgrade03","R-Vehicle-Metals02","R-Struc-Research-Upgrade04","R-Wpn-Cannon-Accuracy01","R-Wpn-Cannon-Damage04","R-Struc-Factory-Upgrade04","R-Struc-Power-Upgrade01","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5","R-Vehicle-Engine03","R-Cyborg-Metals03","R-Wpn-Cannon-Damage06","R-Struc-Research-Upgrade06","R-Wpn-Cannon-Accuracy02","R-Wpn-Cannon6TwinAslt","R-Vehicle-Metals04","R-Cyborg-Hvywpn-Acannon","R-Wpn-Cannon-ROF03","R-Sys-Sensor-Upgrade01","R-Struc-Power-Upgrade01c","R-Vehicle-Metals06","R-Wpn-Cannon-Damage07","R-Struc-Factory-Upgrade07","R-Cyborg-Metals06","R-Wpn-Cannon-ROF05","R-Wpn-Cannon-Damage09"];
const priorities=[["R-Wpn-Cannon-Damage05", "R-Wpn-Cannon-ROF02", "R-Cyborg-Hvywpn-HPV", "R-Vehicle-Metals04", "R-Cyborg-Metals03", "R-Wpn-Cannon-Accuracy02"], ["R-Vehicle-Armor-Heat03", "R-Defense-WallUpgrade04", "R-Wpn-Cannon-Damage04", "R-Cyborg-Armor-Heat02", "R-Cyborg-Hvywpn-HPV", "R-Wpn-Cannon-ROF02"], ["R-Wpn-Cannon5", "R-Wpn-Cannon-Damage05", "R-Wpn-Cannon6TwinAslt", "R-Cyborg-Hvywpn-Acannon", "R-Wpn-Cannon-ROF02"]].map(p=>[...p,...opening,...researchPlan,"R-Vehicle-Armor-Heat04","R-Wpn-Cannon-Damage09"]);
let completed={};
function eventDroidBuilt(d,factory){
 if(d.player===me)debug("RBUNIT "+gameTime+" "+d.body+" "+d.propulsion);
 if(d.player===me&&guns(d))completed[d.weapons[0].id]=(completed[d.weapons[0].id]||0)+1;
}
function weapons(){return tech===2?["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon4AUTOMk1","Cannon1Mk1"]:["Cannon4AUTOMk1","Cannon6TwinAslt","Cannon5VulcanMk1","Cannon1Mk1"];}
function produce(){
 let funds=spare();
 for(const lab of built(RESEARCH_LAB).filter(structureIdle)){
  if(funds<80)break;
  const priority=campSeen||(gameTime>=180000&&gameTime-lastPressure>160000)
   ?["R-Wpn-Cannon4AMk1","R-Wpn-AAGun01","R-Defense-AASite-QuadBof",...researchList()]:researchList();
  for(const id of priority){
   const topic=getResearch(id,me);
   if(topic&&!topic.done&&pursueResearch(lab,id)){researchOrders++;funds-=85;break;}
  }
 }
 const forces=enumDroid(me);
 let trucks=forces.filter(d=>d.droidType===DROID_CONSTRUCT).length;
 let screen=forces.filter(d=>d.droidType===DROID_CYBORG).length;
 let escort=forces.filter(isFlak).length;
 const need=airRisk()?Math.min(24,(campSeen?10:5)+airCount):0;
 const lineCount=forces.filter(d=>guns(d)&&d.droidType===DROID_WEAPON).length;
 const gun=weapons().find(w=>componentAvailable(w));
 for(const f of built(FACTORY).filter(structureIdle)){
  if(funds<90||!componentAvailable("HalfTrack"))break;
  if(trucks<(gameTime<790000?10:4)){
   if(buildDroid(f,"Engineer","Body1REC","HalfTrack",0,0,"Spade1Mk1")){trucks++;funds-=85;}
   continue;
  }
  if(!componentAvailable("Body5REC"))break;
  if(escort<need&&componentAvailable(flak)&&buildDroid(f,"Cyclone","Body5REC","HalfTrack",0,0,flak)){
   escort++;funds-=220;continue;
  }
  if(chosen&&lineCount>=[125,95,58][mix]&&screen<[10,38,78][mix])continue;
  if(gun==="Cannon1Mk1"&&forces.length>=(airRisk()?122:135))continue;
  if(gun&&buildDroid(f,"Line "+gun,"Body5REC","HalfTrack",0,0,gun))funds-=230;
 }
 for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
  if(funds<160||screen>=(chosen?[10,38,78][mix]:17)||forces.length>140)break;
  const heavy=["Cyb-Hvywpn-Acannon","Cyb-Hvywpn-HPV","Cyb-Hvywpn-Mcannon"].find(w=>componentAvailable(w));
  if(buildDroid(f,"Guard "+(heavy||"LC"),heavy?"CyborgHeavyBody":"CyborgLightBody","CyborgLegs",0,0,heavy||"CyborgCannon")){funds-=120;screen++;}
 }
}
// RO_1v1Full_FIX has 29 traversable columns between the cliffs.
const wallY=home.y<goal.y?40:mapHeight-41;
const gateColumns=[6,7,8,28,29,30];
const plan=[];
for(let x=4;x<=32;x++){
 const gate=gateColumns.includes(x);
 const kind=gate?"A0HardcreteMk1Gate":(x%3===0||x===4||x===32?"WallTower02":"A0HardcreteMk1Wall");
 plan.push({x:x,y:wallY,kind:kind});
}
plan.sort((a,b)=>Math.abs(a.x-18)-Math.abs(b.x-18));
let assigned={};
function maintain(){
 const workers=enumDroid(me,DROID_CONSTRUCT);
 const idle=workers.filter(d=>![DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR].includes(d.order));
 if(!idle.length)return;
 const here=enumStruct(me).filter(s=>s.y===wallY);
 const cells={};
 for(const s of here)cells[s.x]=s;
 for(const cell of plan){
  if(!idle.length)break;
  const x=cell.x, s=cells[x];
  if(s&&s.status===BUILT)continue;
  const owner=workers.find(d=>d.id===assigned[x]);
  if(owner&&[DORDER_BUILD,DORDER_HELPBUILD].includes(owner.order))continue;
  if(!isStructureAvailable(cell.kind,me)||spare()<50)continue;
  const d=nearest(idle,cell);
  if(s?orderDroidObj(d,DORDER_HELPBUILD,s):orderDroidBuild(d,DORDER_BUILD,cell.kind,x,wallY)){
   assigned[x]=d.id;idle.splice(idle.indexOf(d),1);
  }
 }
 for(const s of here.filter(s=>s.status===BUILT&&s.health<96).sort((a,b)=>a.health-b.health)){
  if(!idle.length)break;
  const d=nearest(idle,s);
  if(orderDroidObj(d,DORDER_REPAIR,s))idle.splice(idle.indexOf(d),1);
 }
 defendSky(idle);
 // Clear gate approaches once the builders have sealed the line.
 for(const d of idle){
  if(!released&&(d.y-wallY)*uy>-3&&d.order!==DORDER_MOVE)
   orderDroidLoc(d,DORDER_MOVE,clamp(d.x,10,26),wallY-Math.sign(uy)*7);
 }
 if(released||!idle.length||spare()<220)return;
 const guns=enumStruct(me,"WallTower02").filter(s=>s.y!==wallY);
 for(let i=0;i<2&&idle.length&&guns.length+i<24;i++){
  const k=guns.length+i;
  const pos={x:5+((k*7)%12)*2,y:wallY-Math.sign(uy)*(3+3*Math.floor(k/12))};
  const d=nearest(idle,pos);
  const loc=pickStructLocation(d,"WallTower02",pos.x,pos.y);
  if(loc&&distance(loc,pos)<3&&orderDroidBuild(d,DORDER_BUILD,"WallTower02",loc.x,loc.y))idle.splice(idle.indexOf(d),1);
 }
}
let released=false, nextRotate=0, search=false;
function move(d,p){
 if(distance(d,p)<1.6)return;
 if(droidCanReach(d,p.x,p.y))orderDroidLoc(d,DORDER_MOVE,p.x,p.y);
}
// Use observed ground contacts only. A group attacking one gate should draw
// reinforcements before it opens. Leave the opposite wing covered.
let alarmUntil=0, alarmX=18, alarmActive=false;
function assignGuard(army,enemies){
 const front=e=>(e.y-wallY)*uy;
 const near=enemies.filter(e=>e.type===DROID&&front(e)<8);
 const intruders=near.filter(e=>front(e)<-1);
 const left=near.filter(e=>e.x<15),right=near.filter(e=>e.x>21);
 const group=left.length>=right.length?left:right;
 if(intruders.length||group.length>=6){
  const focus=intruders.length?intruders:group;
  alarmX=Math.round(focus.reduce((v,e)=>v+e.x,0)/focus.length);
  alarmUntil=gameTime+12000;
 }
 const active=gameTime<alarmUntil;
 if(active!==alarmActive)debug("GUARD "+gameTime+" "+active+" "+alarmX);
 alarmActive=active;
 if(!active)return false;
 const anchor={x:alarmX,y:wallY-uy*5};
 const local=army.filter(d=>front(d)<12).sort((a,b)=>distance(a,anchor)-distance(b,anchor));
 const count=Math.ceil(local.length*(intruders.length ? .85 : .68));
 const deep=intruders.filter(e=>front(e)<-7);
 for(let i=0;i<count;i++){
  const d=local[i];
  const pursuing=deep.length&&i<Math.min(count*.65,deep.length*3+10);
  const target=nearest(pursuing?deep:intruders,d);
  if(target&&front(d)>-16&&fallback(d,distance(d,target),7,target,across(d)))continue;
  if(!chosen&&target&&distance(d,target)<4&&front(d)>-16){
   move(d,{x:clamp(d.x+(d.x<target.x?-3:3),4,32),y:d.y-3*Math.sign(uy)});continue;
  }
  if(target){orderDroidObj(d,DORDER_ATTACK,target);continue;}
  // Stagger ranks across the pressured shoulder, with a clear gate approach.
  const x=clamp(alarmX+(alarmX<18?1:-1)*((d.id%11)-2),4,32);
  const p={x,y:wallY-uy*(3+Math.floor(d.id/11)%5)};
  const close=nearest(near,d);
  if(close&&front(d)>-10&&fallback(d,distance(d,close),7,close,across(d)))continue;
  if(close&&distance(d,close)<6&&front(close)<1)orderDroidObj(d,DORDER_ATTACK,close);
  else move(d,p);
 }
 for(const d of local.slice(count)){
  const p={x:alarmX<18?26:10,y:wallY-uy*6};
  if(distance(d,p)>6)move(d,p);
 }
 return true;
}

// Send a mobile column out through the free gate when a large flank commits.
// Keep those orders separate from the wall defenders and track by ID.
let sortie=[],freeGate=0,dispatched=false;
function counterRaid(army,enemies,foes){
 const ydir=Math.sign(uy);
 const pressure=enemies.filter(e=>e.type===DROID&&(e.y-wallY)*ydir<9);
 if(!dispatched&&pressure.length>=12&&army.length>=(posture===2?40:65)){
  const l=pressure.filter(e=>e.x<16).length,r=pressure.filter(e=>e.x>20).length;
  if(posture===2||Math.max(l,r)>=pressure.length*.75){
   freeGate=l>r?29:7;
   const gate={x:freeGate,y:wallY};
   sortie=army.filter(d=>d.droidType===DROID_WEAPON).sort((a,b)=>distance(a,gate)-distance(b,gate)).slice(0,Math.floor(army.length*(posture===2 ? .65:.41))).map(d=>d.id);
   dispatched=true;
   debug("SORTIE "+gameTime+" "+freeGate+" "+sortie.length);
  }
 }
 if(!dispatched)return;
 const production=foes.filter(e=>e.type===STRUCTURE&&(e.stattype===FACTORY||e.stattype===CYBORG_FACTORY));
 for(let i=army.length-1;i>=0;i--){
  const d=army[i];
  if(!sortie.includes(d.id))continue;
  army.splice(i,1);
  const z=(d.y-wallY)*ydir, x=freeGate+d.id%3-1;
  if(z<4){move(d,{x,y:wallY+ydir*6});continue;}
  if(depth(d)<span-21){move(d,{x,y:goal.y-ydir*12});continue;}
  const t=nearest(production,d)||nearest(foes.filter(e=>depth(e)>span-22),d);
  if(t)orderDroidObj(d,DORDER_ATTACK,t);
  else move(d,goal);
 }
}

let breached=false;
function fight(){
 const all=enumDroid(me);
 const contacts=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true);
 const planes=contacts.filter(e=>e.type===DROID&&e.isVTOL);
 const foes=contacts.filter(e=>e.type===STRUCTURE||(e.type===DROID&&!e.isVTOL));
 const enemies=foes.filter(e=>guns(e));
 const inside=enemies.some(e=>e.type===DROID&&(e.y-wallY)*uy < -3);
 if(inside!==breached)debug("RBBASE "+gameTime+" "+inside);
 breached=inside;
 decide(all.filter(guns),enemies,planes);
 recon(all,foes,planes);
 const repair=built("A0RepairCentre3").length;
 const army=all.filter(d=>guns(d)&&d.canHitGround&&!scouts.includes(d.id)&&d.order!==DORDER_RECYCLE);
 const line=army.filter(d=>d.droidType===DROID_WEAPON);
 const aa=all.filter(isFlak);
 cover(aa,planes,line);
 if(!released&&chosen&&posture!==0&&army.length>=(posture===1?78:112)&&gameTime>(posture===1?350000:810000)){
  released=true;debug("ADVANCE "+gameTime);
 }
 if(!released&&!(posture===1&&thermalSeen))counterRaid(army,enemies,foes);
 if(!army.length)return;
 if(!released&&!(chosen&&posture===1)&&gameTime<1080000&&assignGuard(army,enemies))return;
 if(quiet()&&(campSeen||scouted)&&army.length>=75&&(aa.length>=5||gameTime>550000))released=true;
 const best=weapons().find(w=>componentAvailable(w));
 // Convert the reserve at factory throughput, oldest cannon first.
 const old=line.filter(d=>!scouts.includes(d.id)&&d.weapons[0].id==="Cannon1Mk1"&& !enemies.some(e=>distance(e,d)<10));
 const pending=all.filter(d=>d.order===DORDER_RECYCLE).length;
 if(best!=="Cannon1Mk1"&&!released&&gameTime>=nextRotate&&all.length-pending>=122&&spare()>500&&old.length){
  for(const d of old.slice(0,5))orderDroid(d,DORDER_RECYCLE);
  nextRotate=gameTime+8500;return;
 }
 const good=line.filter(d=>d.weapons[0].id!=="Cannon1Mk1");
 const heavy=army.filter(d=>d.droidType===DROID_CYBORG&&d.body==="CyborgHeavyBody").length;
 // Form a strike group around upgraded Cobra half-tracks. Attack as a wave, not in single file.
 const readyGun=good.filter(d=>d.health>70&&d.propulsion==="HalfTrack").length;
 if(!released&&((readyGun>=80 && army.length>=106) || (readyGun>=65 && heavy>=15) ||
    gameTime>1080000 || (enemies.some(e=>depth(e)<16)&&good.length>68))){
  released=true;
  debug("RBOT PUSH "+me+" "+gameTime+" "+readyGun+" "+heavy);
 }
 const sorted=army.filter(d=>d.order!==DORDER_RTR).sort((a,b)=>depth(b)-depth(a));
 if(!sorted.length)return;
 const tip=depth(sorted[Math.floor(sorted.length*.15)]);
 const bulk=depth(sorted[Math.floor(sorted.length*.40)]);
 const attack=released?Math.min(Math.max(36,tip+10),Math.max(36,bulk+14),span+3):Math.abs(wallY-home.y)-6;
 if(tip>span-10)search=true;
 const rush=enemies.some(x=>depth(x)<17);
 // Keep the unengaged wing advancing rather than bunching at the closest contact.
 const lead=Math.min(span+3, Math.max(40,tip+10));
 const buildings=foes.filter(e=>e.type===STRUCTURE);
 for(const d of army){
  if(repair&&d.order===DORDER_RTR&&d.health<96)continue;
  if(repair&&d.health<(rush?20:34)){orderDroid(d,DORDER_RTR);continue;}
  const lane=(Math.floor(d.id/2)%15-7)*[1.45,.85,1.8][posture];
  const borg=d.droidType===DROID_CYBORG;
  const aircraft=d.canHitAir?nearest(planes,d):null;
  if(aircraft&&distance(d,aircraft)<10){orderDroidObj(d,DORDER_ATTACK,aircraft);continue;}
  const near=nearest(enemies,d);
  const gap=near?distance(near,d):1000;
  const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  const structure=nearest(buildings,d);
  if(structure&&gap>range&&distance(d,structure)<range+1){orderDroidObj(d,DORDER_ATTACK,structure);continue;}
  if(search&&foes.length===0){
   const i=Math.floor(gameTime/14000)+d.id;
   const p=tile(span-((i%6)*6),(i%5-2)*5);
   if(droidCanReach(d,p.x,p.y))orderDroidLoc(d,DORDER_SCOUT,p.x,p.y);
   continue;
  }
  if(near&&fallback(d,gap,range,near,lane))continue;
  if(posture!==0&&near&&gap<=range-.3){orderDroidObj(d,DORDER_ATTACK,near);continue;}
  if(!chosen&&!released&&!rush&&depth(d)>12&&gap<range-2){
   move(d,tile(depth(d)-5,across(d)*.85+lane*.15));continue;
  }
  
  if(released&&(d.y-wallY)*uy<2&&gap>5){
   const gate=d.x<18?7:29;
   move(d,{x:gate+(d.id%3)-1,y:wallY+Math.sign(uy)*5});continue;
  }
  if(posture!==1&&released&&near&&gap<14&&gap>6){
   const pos=tile(depth(near)+(borg?4:2),lane*.55+across(near)*.45);
   move(d,pos);continue;
  }
  const pos=tile((released&&gap>16?lead:attack)+(borg?4:0),lane);
  if(released&&posture===1&&near&&gap<16&&gap>=range){
   move(d,tile(depth(near)-range+2,across(near)*.7+lane*.3));continue;
  }
  if(near&&gap<range+4&&depth(near)<depth(d)-2){orderDroidObj(d,DORDER_ATTACK,near);continue;}
  if(search&&foes.length&&gap>range+3){move(d,nearest(foes,d));continue;}
  move(d,pos);
 }
}
setTimer("produce",800);
setTimer("maintain",1600);
setTimer("fight",500);


// Multiplayer banter. Combat decisions never depend on chat or its availability.
const spoken = {};
let nextLine = 5000, lineCount = 0;
function quip(event, lines){
 if(spoken[event] || gameTime < nextLine || lineCount >= 5)return;
 spoken[event]=true;
 nextLine=gameTime+120000;
 lineCount++;
 chat(ALL_PLAYERS,lines[Math.floor(Math.random()*lines.length)]);
}
function battleChat(){
 if(!isMultiplayer || gameTime<nextLine || lineCount>=5)return;
 if(gameTime<30000){
  quip("start",["Good luck, Commander. Mind the gates.","Welcome, Commander. Hope you brought a siege plan."]);
  return;
 }
 const units=enumDroid(me).filter(guns);
 if(units.some(d=>distance(d,goal)<16)){
  quip("base",["Nice base. Where should I park?","Permission to enter? Never mind."]);
 }else if(visible().some(e=>e.type===DROID&&guns(e)&&depth(e)<15)){
  quip("breach",["You found a way in. Nicely done.","Well played. Time for a new wall."]);
 }else if(released && units.some(d=>(d.y-wallY)*uy>3)){
  quip("advance",["Gates open. Your turn to defend.","My cannons would like a word."]);
 }else if(!released && visible().some(e=>e.type===DROID&&guns(e)&&Math.abs(e.y-wallY)<7)){
  quip("contact",["You can knock, but I am not opening that gate.","Testing the brickwork, Commander?"]);
 }
}
setTimer("battleChat",2500);


