// Standalone Warzone 2100 4.7 skirmish AI for RO_1v1Full_FIX, T1 full bases.
// Original production, lab priorities and wall plan from TurnMiddle.
// Orders and observations use friendly objects and currently visible enemies.
const home=startPositions[me], goal=startPositions[1-me];
const uy=Math.sign(goal.y-home.y);
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
function nearest(list,p){
 let found=null, min=Infinity;
 for(const x of list){const d=(x.x-p.x)**2+(x.y-p.y)**2;if(d<min){min=d;found=x;}}
 return found;
}
const built=k=>enumStruct(me,k).filter(s=>s.status===BUILT);
const spare=()=>playerPower(me)-queuedPower(me);
const guns=d=>d.weapons&&d.weapons.length>0;
const rbY=y=>uy>0?y:mapHeight-1-y;
const gateType="A0HardcreteMk1Gate",rbTower="WallTower02";
const rbFire=d=>guns(d)&&["CyborgFlamer01","Cyb-Wpn-Thermite"].includes(d.weapons[0].id);
let rbStage=0,rbTrucks=4,rbRepairs=0;
const rbLabs=[["R-Cyborg-Metals01", "R-Cyborg-Metals02", "R-Defense-Pillbox05", "R-Defense-HardcreteGate", "R-Cyborg-Metals03", "R-Struc-Factory-Upgrade04", "R-Struc-Research-Upgrade06"], ["R-Wpn-Flamer-Damage03", "R-Vehicle-Metals01", "R-Vehicle-Metals02", "R-Vehicle-Body11", "R-Vehicle-Metals03", "R-Vehicle-Metals04", "R-Vehicle-Metals05"], ["R-Struc-Factory-Upgrade01", "R-Vehicle-Body05", "R-Wpn-Cannon-Damage03", "R-Wpn-Flamer-Damage04", "R-Sys-Sensor-Upgrade01", "R-Wpn-Flame2"], ["R-Wpn-Cannon-Damage02", "R-Wpn-Cannon-Accuracy01", "R-Wpn-Cannon4AMk1", "R-Cyborg-Metals04", "R-Cyborg-Metals05"], ["R-Struc-Research-Upgrade02", "R-Struc-Research-Upgrade03", "R-Struc-Research-Upgrade04", "R-Struc-Research-Upgrade05", "R-Sys-Sensor-Upgrade02", "R-Wpn-Cannon-Damage04"]];
function rbProduce(){
 const army=enumDroid(me),plants=built(FACTORY),camps=built(CYBORG_FACTORY);
 let money=spare();
 for(const [i,l] of built(RESEARCH_LAB).sort((a,b)=>a.id-b.id).entries()){
  if(!structureIdle(l)||money<80)continue;
  const lane=rbLabs[i%5];
  const early=[["R-Defense-HardcreteWall","R-Defense-HardcreteGate","R-Defense-WallTower02"],["R-Wpn-Flamer01Mk1"],["R-Vehicle-Prop-Halftracks"],["R-Wpn-Cannon1Mk1"],[]];
  const topics=early[i%5].concat(lane,rbLabs.flat());
  for(const id of topics){
   const r=getResearch(id,me);
   if(r&&!r.done&&pursueResearch(l,id)){money-=80;break}
  }
 }
 const idleC=camps.filter(structureIdle);
 let count=army.filter(rbFire).length+camps.length-idleC.length;
 const flame=componentAvailable("Cyb-Wpn-Thermite")?"Cyb-Wpn-Thermite":"CyborgFlamer01";
 for(const c of idleC){
  if((plants.length&&count>=rbFirePlan)||money<75||!componentAvailable(flame))break;
  if(buildDroid(c,"Flamer","CyborgLightBody","CyborgLegs",0,0,flame)){count++;money-=75}
 }
 const body=componentAvailable("Body11ABT")?"Body11ABT":"Body5REC";
 let tanks=army.filter(d=>guns(d)&&d.droidType===DROID_WEAPON).length+plants.filter(f=>!structureIdle(f)).length;
 for(const f of plants.filter(structureIdle)){
  if(money<85)break;
  if(rbTrucks<15){
   if(buildDroid(f,"Truck","Body1REC","wheeled01",0,0,"Spade1Mk1")){rbTrucks++;money-=85}
   continue;
  }
  if(body==="Body5REC"&&tanks>=40||camps.length&&tanks>=rbTankPlan&&count<rbFirePlan||!componentAvailable(body)||!componentAvailable("HalfTrack")||!componentAvailable("Cannon1Mk1"))break;
  if(buildDroid(f,"Light Cannon",body,"HalfTrack",0,0,"Cannon1Mk1")){tanks++;money-=140}
 }
}
const rbFront=[],rbBack=[],rbClaims={};
for(let x=4;x<=32;x++)rbFront.push({x,y:rbY(37),kind:gateType});
// Keep the left approach free of hardpoints.
for(const x of [17,22,26,30])rbFront.push({x,y:rbY(36),kind:rbTower});
for(let x=4;x<=32;x++)rbBack.push({x,y:rbY(38),kind:gateType});
for(let x=25;x<=32;x++)rbBack.push({x,y:rbY(26),kind:"PillBox5"});
let parked={},clearing=false;
// The replay lost every truck at rows 36-38. Keep a rear reserve, and
// withdraw working crews as soon as contacts can fire on the gate line.
function exposed(p){
 return contacts.some(e=>distance(e,p)<=Math.max(9,Math.ceil((e.range||0)/128)+2));
}
const assignedSite={};
function parkTrucks(trucks,offset=0){
 let clear=true;
 for(const [i,d] of trucks.slice().sort((a,b)=>a.id-b.id).entries()){
  const busy=[DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR].includes(d.order);
  if(busy)orderDroid(d,DORDER_STOP);
  if(d.x<=15&&rbY(d.y)>=22)clear=false;
  const bay=tileAt(17+(i+offset)%15,23-Math.floor((i+offset)/15));
  if(distance(d,bay)<=1&&d.x>15&&rbY(d.y)<25){
   if(d.order===DORDER_MOVE)orderDroid(d,DORDER_STOP);
   continue;
  }
  if(!busy&&d.order===DORDER_MOVE&&parked[d.id]===bay.x)continue;
  if(orderDroidLoc(d,DORDER_MOVE,bay.x,bay.y))parked[d.id]=bay.x;
 }
 return clear;
}
function gateCounts(){
 const gates=built(gateType);
 return [37,38].map(y=>gates.filter(g=>rbY(g.y)===y).length);
}
function rbWall(){
 const all=enumStruct(me);
 let trucks=enumDroid(me,DROID_CONSTRUCT).sort((a,b)=>a.id-b.id);

 if(clearing||rbStage===2){parkTrucks(trucks);return;}
 // Use all builders before contact. Then keep the rear quarter safe and
 // evacuate individual work sites rather than abandoning both gate rows.
 const reserve=contacts.length?Math.ceil(trucks.length/4):0;
 const safe=[];
 for(const [i,d] of trucks.entries()){
  const site=assignedSite[d.id];
  if(i<reserve||exposed(d)||(site&&exposed(site))){
   delete assignedSite[d.id];parkTrucks([d],i);
  }else safe.push(d);
 }
 trucks=safe;
 const idle=trucks.filter(d=>![DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR,DORDER_DEMOLISH].includes(d.order));
 function spend(d){idle.splice(idle.indexOf(d),1)}
 if(rbStage!==2){
  const hurt=all.filter(s=>s.status===BUILT&&rbY(s.y)>=25&&s.health<100&&!exposed(s)).sort((a,b)=>a.health-b.health);
  for(const s of hurt){
   if(!idle.length)break;
   const d=nearest(idle,s);
   if(!d)continue;
   if(orderDroidObj(d,DORDER_REPAIR,s)){
    assignedSite[d.id]={x:s.x,y:s.y};delete parked[d.id];spend(d);rbRepairs++;
    if(rbRepairs%25===1)debug("PATCH "+gameTime+" "+s.id+" "+s.health+" "+rbRepairs);
   }
  }
 }
 // During recovery, rebuild only from behind the line, away from contacts.
 const front=rbFront.filter(p=>!roundNo||!contacts.some(e=>distance(p,e)<10));
 const plan=front.concat(rbBack).filter(p=>!exposed(p));
 const jobs=plan.filter(p=>{
  const s=all.find(q=>q.x===p.x&&q.y===p.y);
  const owner=trucks.find(d=>d.id===rbClaims[p.x+100*p.y]);
  return (!s||s.status!==BUILT)&&!(owner&&[DORDER_BUILD,DORDER_HELPBUILD].includes(owner.order))&&isStructureAvailable(p.kind,me);
 });
 for(const d of idle.slice()){
  const allowed=jobs;
  const frontGates=allowed.filter(j=>j.kind===gateType&&rbY(j.y)===38);
  const pool=frontGates.length?frontGates:allowed.filter(j=>j.kind===gateType);
  const p=nearest(pool.length?pool:allowed,d);
  if(!p)continue;
  if(spare()<50)break;
  const s=all.find(q=>q.x===p.x&&q.y===p.y);
  delete parked[d.id];
  if(s?orderDroidObj(d,DORDER_HELPBUILD,s):orderDroidBuild(d,DORDER_BUILD,p.kind,p.x,p.y)){
   assignedSite[d.id]={x:p.x,y:p.y};rbClaims[p.x+100*p.y]=d.id;spend(d);jobs.splice(jobs.indexOf(p),1);
  }
 }
 for(const d of idle){
  const index=trucks.findIndex(q=>q.id===d.id);
  const pos=tileAt(17+index%15,23);
  if(d.order!==DORDER_MOVE&&distance(d,pos)>2&&droidCanReach(d,pos.x,pos.y))orderDroidLoc(d,DORDER_MOVE,pos.x,pos.y);
 }
}


const rbFirePlan=75,rbTankPlan=60;

// Mirror depth for the south start. Left is map-left as in the replay.
const tileAt=(x,y)=>({x,y:rbY(y)});
const median=a=>a.sort((a,b)=>a-b)[Math.floor(a.length/2)];
const researched=id=>{const r=getResearch(id,me);return !!r&&r.done};
const approach=mapHeight-30, factoryFront=mapHeight-22;
let contacts=[],roundNo=0,wave={},sent=0,orders={};
// Friendly gates open automatically. No gap detector or demolition orders.
function leftExits(structures){
 const gates=new Set(built(gateType).map(s=>s.id));
 const blocked=new Set(structures.filter(s=>[36,37,38].includes(rbY(s.y))&&!gates.has(s.id)).map(s=>s.x));
 const exits=[];
 for(let x=4;x<=14;x++)if(!blocked.has(x))exits.push(x);
 return exits;
}
function issue(d,step,p,kind=DORDER_MOVE){
 const prev=orders[d.id];
 // Keep accepted orders intact, including attacks during a native scout order.
 if(prev&&prev.step===step){
  if(d.order===kind||distance(d,p)<2)return;
  if(gameTime-prev.at<4000)return;
  if(kind===DORDER_SCOUT&&(d.action||d.order===DORDER_ATTACK))return;
 }
 if(droidCanReach(d,p.x,p.y)&&orderDroidLoc(d,kind,p.x,p.y))
  orders[d.id]={step,at:gameTime};
}
function rally(army){
 for(const d of army){
  // A common gathering area, with no tank/borg sorting.
  if(d.x>=4&&d.x<=14&&rbY(d.y)>=26&&rbY(d.y)<=34&&d.order!==DORDER_MOVE)continue;
  issue(d,"rally",tileAt(6+d.id%6,28+Math.floor(d.id/6)%5));
 }
}
function rbAdvance(){
 const all=enumDroid(me),army=all.filter(guns);
 if(!army.length&&rbStage!==2){rbStage=0;clearing=false;parked={};return;}
 const cap=Math.min(150,getDroidLimit(me));
 const full=all.length>=cap;
 const structures=enumStruct(me);
 contacts=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
           .filter(e=>e.type===DROID&&!e.isVTOL&&guns(e));

 if(gameTime%10000<500)debug("LINEUP "+[gameTime,army.length,all.length,rbStage,army.filter(d=>d.x<=14&&rbY(d.y)>=24).length,...gateCounts()].join(" "));
 const invaded=contacts.some(e=>rbY(e.y)<25);
 const staged=army.filter(d=>d.x<=14&&rbY(d.y)>=24&&rbY(d.y)<=36);
 const ready=researched("R-Cyborg-Metals04")&&researched("R-Sys-Sensor-Upgrade01");
 const equipped=researched("R-Vehicle-Metals04")&&researched("R-Sys-Sensor-Upgrade02");
 const canResearch=built(RESEARCH_LAB).length>0;
 if(rbStage===0){

  // One production batch of tolerance on the opening. Refill to cap on retries.
  const reserve=roundNo?0:built(FACTORY).length;
  if(all.length+reserve<cap||(!ready&&canResearch&&!invaded)){if(roundNo)rally(army);return;}
  rbStage=1;
  debug("ASSEMBLE "+gameTime+" "+army.length);
 }
 if(rbStage===1){
  const exits=leftExits(structures);
  const packed=staged.length>=army.length*.9;
  // Launch through the friendly line, even with every gate intact.
  if(!exits.length||!packed||(!equipped&&canResearch&&!invaded)||
     (!full&&(roundNo||!invaded))||!staged.some(d=>droidCanReach(d,exits[Math.floor(exits.length/2)],rbY(42)))){
   rally(army);
   return;
  }
  clearing=true;
  const builders=enumDroid(me,DROID_CONSTRUCT);
  if(!parkTrucks(builders))return;
  debug("CLEAR "+gameTime+" "+gateCounts().join(" ")+" "+builders.map(d=>[d.id,d.x,d.y].join(":")).join(","));
  wave={};orders={};sent=army.length;roundNo++;rbStage=2;
  for(const d of army){
   const x=exits[d.id%exits.length];
   wave[d.id]={exit:tileAt(x,42)};
  }
  debug("DRIVE "+[gameTime,roundNo,sent,staged.length,exits.length,army.map(d=>d.id).join(",")].join(" "));
 }
 const active=army.filter(d=>wave[d.id]);
 const inside=active.filter(d=>rbY(d.y)>=approach);
 const resistance=contacts.filter(e=>rbY(e.y)>=approach-5);
 // Recall a broken wave earlier when outnumbered. Don't abort a successful finish.
 if(!active.length||(active.length<sent/2&&resistance.length>inside.length&&inside.length<sent/3)||
    (active.length<sent/4&&inside.length===0)){
  debug("REGROUP "+[gameTime,active.length,inside.length,resistance.length].join(" "));
  rbStage=0;clearing=false;parked={};wave={};orders={};rally(army);return;
 }
 // Keep newly produced units home until the next full push.
 rally(army.filter(d=>!wave[d.id]));
 const middle=inside.length&&median(inside.map(d=>d.x))>=mapWidth/2-2;
 const plants=enumRange(goal.x,goal.y,Math.max(mapWidth,mapHeight),ENEMIES,true)
  .filter(e=>e.type===STRUCTURE&&[FACTORY,CYBORG_FACTORY,VTOL_FACTORY].includes(e.stattype));
 for(const d of active){
  const u=wave[d.id],y=rbY(d.y);
  if(u.exit&&y<39){
   issue(d,"gate",u.exit);
   continue;
  }
  u.exit=null;
  if(y>=approach)u.arrived=true;
  if(!u.arrived){
   // Hold the left half all the way downfield before turning.
   issue(d,"left",tileAt(6+d.id%6,approach+4));continue;
  }
  // Sweep across the front in open ground. No individual defender targeting.
  if(!u.crossed&&(d.x>=mapWidth/2-3||y>factoryFront||middle))u.crossed=true;
  if(!u.crossed){
   issue(d,"sweep",tileAt(Math.floor(mapWidth/2)+d.id%5,factoryFront-d.id%3));continue;
  }
  if(y>=factoryFront+4)u.entered=true;
  if(!u.entered){
   // Choose an open aisle from the actual visible factory footprints.
   if(!u.entry){
    const lanes=[];
    for(let x=10;x<mapWidth-5;x++){
     if(plants.some(s=>s.stattype===FACTORY&&Math.abs(x-s.x)<=1))continue;
     if(droidCanReach(d,x,rbY(factoryFront+4)))lanes.push(x);
    }
    if(!lanes.length){issue(d,"blocked",goal,DORDER_SCOUT);continue;}
    const pivot={x:Math.floor(mapWidth/2)+(d.id%13)-6,y:rbY(factoryFront+4)};
    u.entry=nearest(lanes.map(x=>tileAt(x,factoryFront+4)),pivot);
   }
   issue(d,"enter",u.entry);continue;
  }
  // Warzone engages defenders on the way to the generator area.
  if(!u.deep&&y>=mapHeight-12)u.deep=true;
  if(!u.deep&&(resistance.length||!plants.length)){
   issue(d,"advance",tileAt(16+3*(d.id%4),mapHeight-9),DORDER_SCOUT);continue;
  }
  if(d.action||d.order)continue;
  const target=nearest(plants,d);
  if(target)orderDroidObj(d,DORDER_ATTACK,target);
  else issue(d,"search",goal,DORDER_SCOUT);
 }
}
setTimer("rbProduce",800);
setTimer("rbWall",500);
setTimer("rbAdvance",500);
