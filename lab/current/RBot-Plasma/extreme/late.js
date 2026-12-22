const castle="X-Super-Cannon",airPlant="A0VTolFactory1",pad="A0VtolPad",bomb="Bomb5-VTOL-Plasmite";
let phase=0, launched=0, raid=false, raids=0,buildAfter=0,progressAt=0,airTick=0;
const plots={},taken={},anchor={};
let castleCount=0,stationCount=0,lastBaseContact=0;
const ordersDue={};
function eventStructureBuilt(s){
 if(s.player!==me||taken[s.id])return;
 taken[s.id]=true;
 if(s.stattype===DEFENSE){
  if(enumStruct(me,castle).some(e=>e.id===s.id)){castleCount++;debug("CASTLE "+gameTime+" "+s.x+" "+s.y+" "+castleCount)}
  if(enumStruct(me,station).some(e=>e.id===s.id)){stationCount++;debug("STATION "+gameTime+" "+s.x+" "+s.y+" "+stationCount)}
 }
}
function slots(kind){
 if(plots[kind])return plots[kind];
 const list=[];
 if(kind===castle){
  for(const offset of [7,4,1,-3,-7,-11,-15,-19,-23,-27,-31,-35])
   for(const x of [11,25,15,21,5,31])list.push({x,y:rear(offset)});
 }else if(kind===airPlant){
  list.push(...blueprint[0]);
 }else{
  const rows=kind===station?[14,12,10,8,6,4,2,18,16]:[34,36,32,30,28,26,24,22,20,18,16,14,12,10,8,6];
  for(const off of rows)for(let x=4;x<=32;x+=2)if(!gateColumns.includes(x))list.push({x,y:rear(off)});
 }
 if(kind===pad)for(let y=35;y>=2;y-=2)for(let x=5;x<=31;x+=2)if(!gateColumns.includes(x))list.push({x,y:rear(y)});
 plots[kind]=list;return list
}
function develop(idle,kind,limit,price,risks){
 if(!idle.length||!isStructureAvailable(kind,me))return;
 const items=enumStruct(me,kind),pending=items.filter(s=>s.status!==BUILT);
 for(const s of pending){
  if(!idle.length||risks.some(e=>distance(e,s)<10))continue;
  const d=nearest(idle,s);
  if(orderDroidObj(d,DORDER_HELPBUILD,s))idle.splice(idle.indexOf(d),1);
 }
 // Count trucks en route as well as visible foundations.
 const due=ordersDue[kind]||(ordersDue[kind]=[]);
 for(let i=due.length-1;i>=0;i--){
  const q=due[i];
  if(items.some(a=>a.x===q.x&&a.y===q.y)||gameTime>=q.until)due.splice(i,1);
 }
 if(due.length+(kind===castle?castleCount+pending.length:kind===station?stationCount+pending.length:items.length)>=limit||!idle.length||gameTime<buildAfter||spare()<price||pending.filter(s=>!risks.some(e=>distance(e,s)<10)).length>=3)return;
 const sites=slots(kind),start=anchor[kind]||0;
 for(let j=0;j<sites.length;j++){
  const idx=(start+j)%sites.length,p=sites[idx];
  if((p.retry||0)>gameTime||risks.some(e=>distance(e,p)<11)||!structureCanFit(kind,p.x,p.y))continue;
  p.retry=gameTime+45000;
  const d=nearest(idle.filter(u=>droidCanReach(u,p.x,p.y)),p);
  if(!d)continue;
  if(orderDroidBuild(d,DORDER_BUILD,kind,p.x,p.y)){
   due.push({x:p.x,y:p.y,until:gameTime+45000});
   debug("BUILD6 "+gameTime+" "+kind+" "+p.x+" "+p.y);
   anchor[kind]=(idx+1)%sites.length;buildAfter=gameTime+2400;
   idle.splice(idle.indexOf(d),1);
   if(kind===castle)for(let k=0;k<2&&idle.length;k++){
    const helper=nearest(idle,p);
    if(orderDroidBuild(helper,DORDER_BUILD,kind,p.x,p.y))idle.splice(idle.indexOf(helper),1);
   }
   return;
  }
 }
}
function expansion(idle,risks){
 if(phase===1){
  if(stationCount<30)develop(idle,station,30,350,risks);
  else if(castleCount<50)develop(idle,castle,50,1000,risks);
  else if(isStructureAvailable(airPlant,me)&&componentAvailable(bomb)){
   phase=2;debug("CONVERT "+gameTime);
  }
 }
 if(phase===2){
  const old=enumStruct(me,"A0LightFactory");
  if(old.length&&idle.length){
   const d=nearest(idle,old[0]);
   if(orderDroidObj(d,DORDER_DEMOLISH,old[0]))idle.splice(idle.indexOf(d),1);
  }
  for(const f of built(airPlant)){
   if(!idle.length||f.modules>=2||!isStructureAvailable("A0FacMod1",me))continue;
   const d=nearest(idle,f);
   if(orderDroidBuild(d,DORDER_BUILD,"A0FacMod1",f.x,f.y))idle.splice(idle.indexOf(d),1);
  }
  if(built(airPlant).length<5)develop(idle,airPlant,5,100,risks);
  else develop(idle,pad,Math.min(55,getStructureLimit(pad,me)),100,risks);
 }
}
function lateProduction(forces,funds){
 const workers=forces.filter(d=>d.droidType===DROID_CONSTRUCT);
 if(phase===1&&workers.length<13&&gameTime>=nextTruck){
  const plant=built(FACTORY).find(structureIdle);
  if(plant&&buildDroid(plant,"Engineer","Body1REC","HalfTrack",0,0,"Spade1Mk1"))nextTruck=gameTime+14000;
 }
 const aircraft=forces.filter(d=>d.isVTOL);
 if(phase===1&&forces.length<52&&funds>1800){
  const factory=built(FACTORY).find(structureIdle);
  if(factory)buildDroid(factory,"Fallback plasma","Body11ABT","HalfTrack",0,0,plasmaGun);
 }
 const excess=forces.length-aircraft.length-(Math.min(150,getDroidLimit(me))-101);
 if(phase===2&&excess>0){
  const pool=forces.filter(d=>guns(d)&&!d.isVTOL).sort((a,b)=>Number(plasmaUnit(a))-Number(plasmaUnit(b))||a.health-b.health);
  let n=excess-pool.filter(d=>d.order===DORDER_RECYCLE).length;
  for(const d of pool)if(n>0&&d.order!==DORDER_RECYCLE&&orderDroid(d,DORDER_RECYCLE))n--;
 }
 if(phase<2||built(pad).length<Math.min(50,getStructureLimit(pad,me)))return;
 const factories=built(airPlant);
 let count=aircraft.length+factories.filter(f=>!structureIdle(f)).length;
 for(const f of factories.filter(structureIdle)){
  if(count>=100||funds<450)break;
  if(buildDroid(f,"Plasmite","Body1REC","V-Tol",0,0,bomb)){count++;funds-=470}
 }
}
function airPlan(units,foes){
 if(gameTime<airTick)return;
 airTick=gameTime+1500;
 const fleet=units.filter(d=>d.isVTOL&&guns(d)&&d.weapons[0].id===bomb);
 const armed=fleet.filter(d=>d.weapons[0].armed===100);
 if(!raid&&armed.length>=100){raid=true;debug("AIR100 "+gameTime+" "+armed.length)}
 const targets=foes.filter(o=>o.type===STRUCTURE&&distance(o,goal)<32);
 const key=[FACTORY,CYBORG_FACTORY,VTOL_FACTORY,POWER_GEN,RESEARCH_LAB];
 if(targets.length&&raid)lastBaseContact=gameTime;
 const primary=targets.filter(s=>key.includes(s.stattype));
 const list=primary.length?primary:targets;
 for(const d of armed){
  if(!raid){if(d.order!==DORDER_HOLD)orderDroid(d,DORDER_HOLD);continue}
  if(d.order===DORDER_ATTACK)continue;
  if(list.length){
   const o=list[Math.floor(d.id/2)%list.length];
   if(orderDroidObj(d,DORDER_ATTACK,o)){raids++;if(raids<6)debug("BOMB "+gameTime+" "+o.id+" "+o.x+" "+o.y)}
  }else if(d.order!==DORDER_MOVE)orderDroidLoc(d,DORDER_MOVE,9+d.id%18,goal.y-Math.sign(uy)*(7+d.id%4));
 }
 if(gameTime>=progressAt){
  progressAt=gameTime+30000;
  if(fleet.length)debug("OBS "+[goal.x,goal.y,foes.length,targets.length,fleet[0].x,fleet[0].y,fleet[0].order,fleet[0].weapons[0].armed].join(" "));
  debug("CREW "+units.filter(d=>d.droidType===DROID_CONSTRUCT).map(d=>[d.x,d.y,d.order].join(",")).join(" "));
  debug("EXT "+[gameTime,phase,built(station).length,built(castle).length,built(FACTORY).length,built(airPlant).length,built(pad).length,fleet.length,armed.length,raids,built(site).length,units.length,spare()].join(" "));
 }
}
function fallbackLine(units,foes){
 for(const d of units){
  if(!guns(d)||d.isVTOL||d.order===DORDER_RECYCLE||d.order===DORDER_RTR)continue;
  const near=nearest(foes,d);
  // Only ground forces pursue surviving units after the base raid.
  if(raids&&lastBaseContact&&gameTime-lastBaseContact>40000){
   if(near&&distance(d,near)<10){
    if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,near);
   }else if(d.order!==DORDER_MOVE)move(d,near||{x:9+d.id%18,y:goal.y-Math.sign(uy)*10});
   continue;
  }
  if(near&&distance(d,near)<9.7&&depth(d)<43){if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,near)}
  else {
   const dest={x:6+d.id%25,y:rear(phase===2?10+d.id%4:castleCount<14?-6-d.id%4:-Math.min(41,16+Math.floor((castleCount-14)/6)*5)-d.id%4)};
   if(d.order!==DORDER_MOVE&&distance(d,dest)>5)move(d,dest);
  }
 }
}
