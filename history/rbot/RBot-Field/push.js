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

const researchPlan=[
 "R-Cyborg-Metals01","R-Wpn-Cannon-Damage01","R-Struc-Research-Upgrade01","R-Struc-Factory-Upgrade01","R-Vehicle-Metals01",
 "R-Cyborg-Metals02","R-Wpn-Cannon-Damage02","R-Struc-Research-Upgrade02","R-Wpn-Cannon-Accuracy01","R-Wpn-Cannon4AMk1",
 "R-Cyborg-Metals03","R-Wpn-Cannon-Damage03","R-Struc-Research-Upgrade04","R-Cyborg-Metals04","R-Cyborg-Hvywpn-HPV",
 "R-Wpn-Cannon-Damage04","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5","R-Cyborg-Hvywpn-Acannon",
 "R-Vehicle-Metals02","R-Vehicle-Body11","R-Vehicle-Prop-Halftracks","R-Cyborg-Metals05","R-Struc-RepairFacility",
 "R-Defense-HardcreteGate","R-Defense-WallTower02","R-Struc-Factory-Upgrade04","R-Struc-Power-Upgrade01",
 "R-Wpn-Cannon-Damage06","R-Wpn-Cannon-ROF03","R-Struc-Research-Upgrade06","R-Wpn-Cannon6TwinAslt",
 "R-Cyborg-Metals07","R-Vehicle-Metals05","R-Wpn-Cannon-Accuracy02","R-Wpn-Cannon-Damage09","R-Wpn-Cannon-ROF05","R-Cyborg-Metals09"];
let completed={};
function eventDroidBuilt(d,factory){
 if(d.player===me&&guns(d))completed[d.weapons[0].id]=(completed[d.weapons[0].id]||0)+1;
}
const sniper="Cannon4AUTOMk1";
const weaponList=["Cannon6TwinAslt","Cannon5VulcanMk1",sniper,"Cannon1Mk1"];
function produce(){
 let funds=spare();
 for(const lab of built(RESEARCH_LAB).filter(structureIdle)){
  if(funds<80)break;
  const priority=campSeen||(gameTime>=180000&&gameTime-lastPressure>160000)
   ?["R-Wpn-Cannon4AMk1","R-Wpn-AAGun01","R-Defense-AASite-QuadBof",...researchPlan]:researchPlan;
  for(const id of priority){
   const topic=getResearch(id,me);
   if(topic&&!topic.done&&pursueResearch(lab,id)){funds-=85;break;}
  }
 }
 const forces=enumDroid(me);
 let trucks=forces.filter(d=>d.droidType===DROID_CONSTRUCT).length;
 let screen=forces.filter(d=>d.droidType===DROID_CYBORG).length;
 let escort=forces.filter(isFlak).length;
 const need=airRisk()?Math.min(24,(campSeen?10:5)+airCount):0;
 const main=weaponList.find(w=>componentAvailable(w));
 // Maintain a long-range battery even after assault cannon unlocks.
 let battery=forces.filter(d=>guns(d)&&d.weapons[0].id===sniper).length;
 for(const f of built(FACTORY).filter(structureIdle)){
  if(funds<(screen<55?420:100))break;
  if(trucks<(gameTime<240000?4:8)){
   if(buildDroid(f,"Engineer","Body1REC","wheeled01",0,0,"Spade1Mk1")){trucks++;funds-=85;}
   continue;
  }
  if(escort<need&&componentAvailable(flak)&&buildDroid(f,"Cyclone",["Body5REC","Body1REC"],"wheeled01",0,0,flak)){
   escort++;funds-=220;continue;
  }
  const gun=componentAvailable(sniper)&&battery<38?sniper:main;
  if(gun===sniper)battery++;
  if(gun==="Cannon1Mk1"&&forces.length>=(airRisk()?122:135))continue;
  if(gun&&buildDroid(f,"Line "+gun,gun==="Cannon1Mk1"?"Body1REC":["Body11ABT","Body5REC","Body1REC"],gun==="Cannon1Mk1"?"wheeled01":["hover01","HalfTrack","wheeled01"],0,0,gun))funds-=230;
 }
 for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
  if(funds<75||screen>=72||forces.length>=149)break;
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
 if(gameTime<240000)return;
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
 // Keep repair queues off the two gate lanes.
 const facility="A0RepairCentre3";
 const shops=enumStruct(me,facility);
 if(idle.length&&isStructureAvailable(facility,me)&&shops.length<2&&spare()>330){
  const side=shops.length&&shops[0].x<18?1:-1;
  const dest={x:18+side*6,y:wallY-Math.sign(uy)*12};
  const truck=nearest(idle,dest);
  const loc=pickStructLocation(truck,facility,dest.x,dest.y);
  if(loc&&distance(loc,dest)<5&&orderDroidBuild(truck,DORDER_BUILD,facility,loc.x,loc.y))
   idle.splice(idle.indexOf(truck),1);
 }
 // Clear gate approaches once the builders have sealed the line.
 for(const d of idle){
  if(!released&&(d.y-wallY)*uy>-3&&d.order!==DORDER_MOVE)
   orderDroidLoc(d,DORDER_MOVE,clamp(d.x,10,26),wallY-Math.sign(uy)*7);
 }
 if(released||!idle.length||spare()<220)return;
 const guns=enumStruct(me,"WallTower02").filter(s=>s.y!==wallY);
 for(let i=0;i<2&&idle.length&&guns.length+i<(gameTime<360000?6:24);i++){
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
 const contacts=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true);
 const planes=contacts.filter(e=>e.type===DROID&&e.isVTOL);
 const foes=contacts.filter(e=>e.type===STRUCTURE||(e.type===DROID&&!e.isVTOL));
 const enemies=foes.filter(e=>guns(e));
 recon(all,foes,planes);
 const repair=built("A0RepairCentre3").length;
 const army=all.filter(d=>guns(d)&&d.canHitGround&&!scouts.includes(d.id)&&d.order!==DORDER_RECYCLE);
 const line=army.filter(d=>d.droidType===DROID_WEAPON);
 const aa=all.filter(isFlak);
 cover(aa,planes,line);
 if(!army.length)return;
 if(quiet()&&(campSeen||scouted)&&army.length>=75&&(aa.length>=5||gameTime>550000))released=true;
 if(line.length+army.filter(d=>d.droidType===DROID_CYBORG).length>=36)released=true;
 const best=weaponList.find(w=>componentAvailable(w));
 // Convert the reserve at factory throughput, oldest cannon first.
 const old=line.filter(d=>!scouts.includes(d.id)&&d.weapons[0].id==="Cannon1Mk1"&& !enemies.some(e=>distance(e,d)<10));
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
 const attack=released?Math.min(span+3,Math.max(48,tip+12)):Math.min(36,span*.30);
 if(tip>span-10)search=true;
 const rush=enemies.some(x=>depth(x)<17);
 const buildings=foes.filter(e=>e.type===STRUCTURE);
 for(const d of army){
  if(repair&&d.order===DORDER_RTR&&d.health<96)continue;
  if(repair&&d.health<(rush?20:released?34:55)){orderDroid(d,DORDER_RTR);continue;}
  const lane=(Math.floor(d.id/2)%15-7)*1.45;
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
  // Fire from behind the wall instead of withdrawing from enemies outside it.
  const behind=(d.y-wallY)*uy<0;
  if(!released&&behind&&near&&(near.y-wallY)*uy>0&&gap<=range-.2){
   orderDroidObj(d,DORDER_ATTACK,near);
   continue;
  }
  if(!released&&!rush&&depth(d)>12&&gap<range-2){
   move(d,tile(depth(d)-5,across(d)*.85+lane*.15));continue;
  }
  
  if(released&&gameTime>450000&&(d.y-wallY)*uy<2&&gap>5){
   const gate=d.x<18?7:29;
   move(d,{x:gate+(d.id%3)-1,y:wallY+Math.sign(uy)*5});continue;
  }
  if(released&&near&&gap<range-.3&&(!borg||gap<3)){
   orderDroidObj(d,DORDER_ATTACK,near);continue;
  }
  if(released&&near&&gap<15&&gap>(borg?3:6)){
   const pos=tile(depth(near)+(borg?4:1),lane*.5+across(near)*.5);
   move(d,pos);continue;
  }
  // Spread the battery behind the forward gun line, with a clear route for repairs.
  const isBattery=d.weapons[0].id===sniper;
  const pos=tile(attack+(released?(borg?2:isBattery?-2:0):(isBattery?2.5:borg?3.5:1)),lane);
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


