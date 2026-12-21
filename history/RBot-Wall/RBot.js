// rbot | Warzone 2100 4.7.0 | high-oil, T1, full-base 1v1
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

const researchPlan=["R-Defense-HardcreteGate","R-Defense-WallTower02","R-Struc-Factory-Upgrade01","R-Struc-Research-Upgrade02","R-Wpn-Cannon-Damage02","R-Defense-WallUpgrade03","R-Vehicle-Metals02","R-Struc-Research-Upgrade04","R-Wpn-Cannon-Accuracy01","R-Wpn-Cannon-Damage04","R-Struc-Factory-Upgrade04","R-Vehicle-Body11","R-Struc-Power-Upgrade01","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5","R-Vehicle-Prop-Hover","R-Vehicle-Engine03","R-Wpn-Cannon-Damage06","R-Struc-Research-Upgrade06","R-Wpn-Cannon-Accuracy02","R-Wpn-Cannon6TwinAslt","R-Vehicle-Metals04","R-Wpn-Cannon-ROF03","R-Sys-Sensor-Upgrade01","R-Struc-Power-Upgrade01c","R-Vehicle-Metals06","R-Wpn-Cannon-Damage07","R-Struc-Factory-Upgrade07","R-Wpn-Cannon-ROF05","R-Wpn-Cannon-Damage09"];
let completed={};
function eventDroidBuilt(d,factory){
 if(d.player===me&&guns(d))completed[d.weapons[0].id]=(completed[d.weapons[0].id]||0)+1;
}
const weaponList=["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon1Mk1"];
function produce(){
 let funds=spare();
 for(const lab of built(RESEARCH_LAB).filter(structureIdle)){
  if(funds<80)break;
  for(const id of researchPlan){
   const topic=getResearch(id,me);
   if(topic&&!topic.done&&pursueResearch(lab,id)){funds-=85;break;}
  }
 }
 const forces=enumDroid(me);
 let trucks=forces.filter(d=>d.droidType===DROID_CONSTRUCT).length;
 let screen=forces.filter(d=>d.droidType===DROID_CYBORG).length;
 const gun=weaponList.find(w=>componentAvailable(w));
 for(const f of built(FACTORY).filter(structureIdle)){
  if(funds<90)break;
  if(trucks<(gameTime<790000?10:4)){
   if(buildDroid(f,"Engineer","Body1REC","wheeled01",0,0,"Spade1Mk1")){trucks++;funds-=85;}
   continue;
  }
  if(gun==="Cannon1Mk1"&&forces.length>=135)continue;
  if(gun&&buildDroid(f,"Line "+gun,gun==="Cannon1Mk1"?"Body1REC":["Body11ABT","Body5REC","Body1REC"],gun==="Cannon1Mk1"?"wheeled01":["hover01","HalfTrack","wheeled01"],0,0,gun))funds-=230;
 }
 for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
  if(funds<160||screen>=8||forces.length>140)break;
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
function fight(){
 const all=enumDroid(me);
 const foes=visible(), enemies=foes.filter(e=>guns(e));
 const repair=built("A0RepairCentre3").length;
 const army=all.filter(d=>guns(d)&&d.canHitGround&&d.order!==DORDER_RECYCLE);
 const line=army.filter(d=>d.droidType===DROID_WEAPON);
 if(!army.length)return;
 const best=weaponList.find(w=>componentAvailable(w));
 // Convert the reserve at factory throughput, oldest cannon first.
 const old=line.filter(d=>d.weapons[0].id==="Cannon1Mk1"&& !enemies.some(e=>distance(e,d)<10));
 const pending=all.filter(d=>d.order===DORDER_RECYCLE).length;
 if(best!=="Cannon1Mk1"&&!released&&gameTime>=nextRotate&&all.length-pending>=122&&spare()>500&&old.length){
  for(const d of old.slice(0,5))orderDroid(d,DORDER_RECYCLE);
  nextRotate=gameTime+8500;return;
 }
 const good=line.filter(d=>d.weapons[0].id!=="Cannon1Mk1");
 const twin=good.filter(d=>d.weapons[0].id==="Cannon6TwinAslt");
 if((good.length>=92&&twin.length>=42)||gameTime>1270000||enemies.some(e=>depth(e)<16)&&good.length>68)released=true;
 const sorted=army.filter(d=>d.order!==DORDER_RTR).sort((a,b)=>depth(b)-depth(a));
 if(!sorted.length)return;
 const tip=depth(sorted[Math.floor(sorted.length*.15)]);
 const bulk=depth(sorted[Math.floor(sorted.length*.40)]);
 const attack=released?Math.min(Math.max(36,tip+10),Math.max(36,bulk+14),span+3):Math.abs(wallY-home.y)-6;
 if(tip>span-10)search=true;
 const rush=enemies.some(x=>depth(x)<17);
 const buildings=foes.filter(e=>e.type===STRUCTURE);
 for(const d of army){
  if(repair&&d.order===DORDER_RTR&&d.health<96)continue;
  if(repair&&d.health<(rush?20:34)){orderDroid(d,DORDER_RTR);continue;}
  const lane=(Math.floor(d.id/2)%15-7)*1.45;
  const borg=d.droidType===DROID_CYBORG;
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
  if(!released&&!rush&&depth(d)>12&&gap<range-2){
   move(d,tile(depth(d)-5,across(d)*.85+lane*.15));continue;
  }
  
  if(released&&(d.y-wallY)*uy<2&&gap>5){
   const gate=d.x<18?7:29;
   move(d,{x:gate+(d.id%3)-1,y:wallY+Math.sign(uy)*5});continue;
  }
  if(released&&near&&gap<14&&gap>6){
   const pos=tile(depth(near)+2,lane*.3+across(near)*.7);
   move(d,pos);continue;
  }
  const pos=tile(attack+(borg?2:0),lane);
  if(near&&gap<range+4&&depth(near)<depth(d)-2){orderDroidObj(d,DORDER_ATTACK,near);continue;}
  if(search&&foes.length&&gap>range+3){move(d,nearest(foes,d));continue;}
  move(d,pos);
 }
}
setTimer("produce",800);
setTimer("maintain",1600);
setTimer("fight",500);

