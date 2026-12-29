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
const rbBorg=d=>guns(d)&&["CyborgFlamer01","Cyb-Wpn-Thermite","CyborgRocket"].includes(d.weapons[0].id);
let rbStage=0,rbRepairs=0;
const rbLabs=[
    ["R-Cyborg-Metals01", "R-Cyborg-Metals02", "R-Cyborg-Metals03", "R-Cyborg-Metals04", "R-Cyborg-Metals05", "R-Defense-Pillbox05", "R-Struc-Factory-Upgrade04"],
    ["R-Wpn-Rocket-Damage02", "R-Wpn-Rocket02-MRL", "R-Wpn-Rocket-Damage03", "R-Wpn-Rocket01-LtAT", "R-Wpn-Rocket-Accuracy01", "R-Wpn-Rocket-Damage04", "R-Wpn-Rocket-ROF01", "R-Wpn-Rocket-Damage05", "R-Wpn-Rocket-ROF02", "R-Wpn-Rocket02-MRLHvy", "R-Wpn-Rocket-ROF03"],
    ["R-Vehicle-Body05", "R-Struc-Factory-Upgrade01", "R-Vehicle-Metals01", "R-Vehicle-Metals02", "R-Vehicle-Body11", "R-Vehicle-Metals03", "R-Vehicle-Metals04", "R-Vehicle-Metals05"],
    ["R-Wpn-Cannon-Damage02", "R-Wpn-Cannon-Accuracy01", "R-Wpn-Cannon4AMk1", "R-Wpn-Cannon-Damage03", "R-Wpn-Cannon-Damage04", "R-Wpn-Cannon-ROF01", "R-Wpn-Cannon-Damage05", "R-Wpn-Cannon-ROF02", "R-Wpn-Cannon-Accuracy02"],
    ["R-Struc-Research-Upgrade02", "R-Struc-Research-Upgrade03", "R-Struc-RepairFacility", "R-Struc-Research-Upgrade04", "R-Sys-Sensor-Upgrade01", "R-Struc-Research-Upgrade05", "R-Struc-Research-Upgrade06", "R-Sys-Sensor-Upgrade02", "R-Wpn-Flamer-Damage03", "R-Wpn-Flamer-Damage04", "R-Wpn-Flame2"]
];
// Priorities that preserve the early anti-armour and research paths on this full-base map.
const opening=["R-Cyborg-Metals01","R-Wpn-Rocket02-MRL","R-Vehicle-Body05",
    "R-Wpn-Cannon4AMk1","R-Struc-Research-Upgrade02"];
const rbFront=[],rbBack=[],rbClaims={};
for(let x=4;x<=32;x++)rbFront.push({x,y:rbY(37),kind:gateType});
// Keep the left approach free of hardpoints.
for(const x of [17,22,26,30])rbFront.push({x,y:rbY(36),kind:rbTower});
for(let x=4;x<=32;x++)rbBack.push({x,y:rbY(38),kind:gateType});
for(let x=25;x<=32;x++)rbBack.push({x,y:rbY(26),kind:"PillBox5"});
let parked={},repairRetry=0;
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

 
 // Use all builders before contact. Then keep the rear quarter safe and
 // evacuate individual work sites rather than abandoning both gate rows.
 const reserve=contacts.length?Math.ceil(trucks.length/4):0;
 const safe=[];
 for(const [i,d] of trucks.entries()){
  const site=assignedSite[d.id];
  if((i<reserve&&![DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR].includes(d.order))||exposed(d)||(site&&exposed(site))){
   delete assignedSite[d.id];parkTrucks([d],i);
  }else safe.push(d);
 }
 trucks=safe;
 const idle=trucks.filter(d=>![DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR,DORDER_DEMOLISH].includes(d.order));
 function spend(d){idle.splice(idle.indexOf(d),1)}
  if(idle.length&&all.some(s=>s.status===BUILT&&rbY(s.y)>=25&&s.health>=50&&s.health<100&&!exposed(s)))credit(11);const hurt=all.filter(s=>s.status===BUILT&&rbY(s.y)>=25&&s.health<(labAction&&labAction[11]?50:100)&&!exposed(s)).sort((a,b)=>a.health-b.health);
  for(const s of hurt){
   if(!idle.length)break;
   const d=nearest(idle,s);
   if(!d)continue;
   if(orderDroidObj(d,DORDER_REPAIR,s)){
    assignedSite[d.id]={x:s.x,y:s.y};delete parked[d.id];spend(d);rbRepairs++;debug("LAB_REPAIR@"+JSON.stringify([labApplied,d.id,s.id]));
    if(rbRepairs%25===1)debug("PATCH "+gameTime+" "+s.id+" "+s.health+" "+rbRepairs);
   }
  }
 // During recovery, rebuild only from behind the line, away from contacts.
 if(labAction){
   managementInfrastructure(idle,spend);
   const kind="A0RepairCentre3";
   if(idle.length && !enumStruct(me,kind).length && isStructureAvailable(kind,me)
        && gameTime>=repairRetry && !contacts.some(e=>rbY(e.y)<32)){
     repairRetry=gameTime+5000;
     const d=idle[0],site=pickStructLocation(d,kind,home.x,rbY(23));
     if(site&&!exposed(site)&&orderDroidBuild(d,DORDER_BUILD,kind,site.x,site.y)){
       assignedSite[d.id]={x:site.x,y:site.y};
       spend(d);
       debug("LAB_BUILD@"+JSON.stringify([labApplied,kind,site.x,site.y,d.id]));
     }
   }
 }
 
 const front=rbFront.filter(p=>!contacts.some(e=>distance(p,e)<10));
 const plan=front.concat(rbBack).filter(p=>!exposed(p));
 const jobs=plan.filter(p=>{
  const s=all.find(q=>q.x===p.x&&q.y===p.y);
  const owner=trucks.find(d=>d.id===rbClaims[p.x+100*p.y]);
  return (!s||s.status!==BUILT)&&!(owner&&[DORDER_BUILD,DORDER_HELPBUILD].includes(owner.order))&&isStructureAvailable(p.kind,me);
 });
 if(idle.length&&jobs.length&&spare()>=50){
   credit(9);if(labAction&&!labAction[9])return;
  }
  for(const d of idle.slice()){
  const allowed=jobs;
  const frontGates=allowed.filter(j=>j.kind===gateType&&rbY(j.y)===(labAction&&labAction[5]?37:38));
  const towers=allowed.filter(j=>j.kind===rbTower);
  const pool=towers.length?towers:frontGates.length?frontGates:allowed.filter(j=>j.kind===gateType);
  const p=nearest(pool.length?pool:allowed,d);
  if(!p)continue;
  if(spare()<50)break;
  const s=all.find(q=>q.x===p.x&&q.y===p.y);
  delete parked[d.id];
  if(s?orderDroidObj(d,DORDER_HELPBUILD,s):orderDroidBuild(d,DORDER_BUILD,p.kind,p.x,p.y)){
   if(p.kind===gateType&&allowed.some(j=>j.kind===gateType&&j.y!==p.y))credit(5);
   debug("LAB_BUILD@"+JSON.stringify([labApplied,p.kind,p.x,p.y,d.id]));assignedSite[d.id]={x:p.x,y:p.y};rbClaims[p.x+100*p.y]=d.id;spend(d);jobs.splice(jobs.indexOf(p),1);
  }
 }
 for(const d of idle){
  const index=trucks.findIndex(q=>q.id===d.id);
  const pos=tileAt(17+index%15,23);
  if(d.order!==DORDER_MOVE&&distance(d,pos)>2&&droidCanReach(d,pos.x,pos.y))orderDroidLoc(d,DORDER_MOVE,pos.x,pos.y);
 }
}


let rbFirePlan=75,rbTankPlan=60;

// Mirror depth for the south start. Left is map-left as in the replay.
const tileAt=(x,y)=>({x,y:rbY(y)});

// Only visible enemy objects are passed to the tactical controller.
let contacts=[], visibleTargets=[];
let labSeq=0, labSent=-1, labWaiting=false, labApplied=0, labLast=-1;
let labAction=null, labReceipts=[], labDeaths=0;
function eventDestroyed(obj) {
    if(obj.player===me && obj.type===DROID) labDeaths++;
}
function labSense(){
    const units=enumDroid(me).filter(guns);
    const avg=(xs,fn)=>xs.length?xs.reduce((s,d)=>s+fn(d),0)/xs.length:0;
    const enemy=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true);
    contacts=enemy.filter(e=>e.type===DROID&&!e.isVTOL&&guns(e));
    const structures=enemy.filter(e=>e.type===STRUCTURE);
    visibleTargets=contacts.concat(structures);
    const labs=built(RESEARCH_LAB), factories=built(FACTORY), camps=built(CYBORG_FACTORY);
    const cx=avg(units,d=>d.x), cy=avg(units,d=>d.y);
    const row=gateCounts();
    const own=enumStruct(me);
    const threat=contacts.filter(d=>rbY(d.y)<=48);
    const attackers=contacts.filter(d=>rbY(d.y)<=30);
    const extra=[threat.length/50,attackers.length/20,
        avg(units,d=>Number(d.health<55)),avg(own,d=>Number(d.health<80)),
        avg(units,d=>Number(rbY(d.y)>40)),avg(factories,d=>Number(structureIdle(d))),
        built("A0ResourceExtractor").length/40,built("A0PowerGenerator").length/10,
        Number(!!getResearch("R-Cyborg-Metals04",me).done),
        Number(!!getResearch("R-Vehicle-Metals04",me).done),
        Number(rbStage===2),avg(units,d=>Number(rbY(d.y)>110))];
    return {feedback:feedback(units),extra,seq:++labSeq,time:gameTime,player:me,width:mapWidth,height:mapHeight,
        home:[home.x,home.y],goal:[goal.x,goal.y],power:playerPower(me),queued:queuedPower(me),
        units:units.length, capacity:getDroidLimit(me),deaths:labDeaths,
        cyborgs:units.filter(rbBorg).length,health:avg(units,d=>d.health),
        x:cx,y:cy,spread:avg(units,d=>Math.hypot(d.x-cx,d.y-cy)),
        moving:avg(units,d=>Number(d.order===DORDER_MOVE||d.order===DORDER_SCOUT)),
        enemies:contacts.length,ex:avg(contacts,d=>d.x),ey:avg(contacts,d=>d.y),
        visibleBuildings:structures.length,buildings:enumStruct(me).length,
        labs:labs.length,idle:labs.filter(structureIdle).length,
        factories:factories.length,camps:camps.length,gates:row,
        trucks:enumDroid(me,DROID_CONSTRUCT).length,
        advance:avg(units,d=>uy*(d.y-home.y)/Math.max(1,Math.abs(goal.y-home.y)))};
}
const managementSites = {};
// Only unassigned builders are passed in. Existing orders are left intact.
function managementInfrastructure(idle, spend) {
    const expand = labAction[8];
    if (spare() < 100) return;
    const all = enumStruct(me);
    const oil = enumStruct(me, "A0ResourceExtractor").length;
    const generators = enumStruct(me, "A0PowerGenerator").length;
    const kind = oil > generators * 4 ? "A0PowerGenerator" : "A0ResourceExtractor";
    if (!isStructureAvailable(kind, me)) return;
    for (const key of Object.keys(managementSites)) {
        if (gameTime - managementSites[key] > 15000) delete managementSites[key];
    }
    const resources = kind === "A0ResourceExtractor"
        ? enumFeature(me, "OilResource").filter(p =>
            !all.some(s => distance(s, p) <= 1) && distance(home, p) <= 24 && !exposed(p))
        : [home];
    let remaining = kind==="A0PowerGenerator" ? Math.ceil(oil/4)-generators : 2;
    for (const d of idle.slice()) {
        if (!remaining) break;
        for (const p of resources) {
            const site = kind === "A0ResourceExtractor" ? p : pickStructLocation(d, kind, p.x, p.y);
            if (!site || !droidCanReach(d, site.x, site.y) || exposed(site)) continue;
            const key = site.x + "," + site.y;
            if (managementSites[key] !== undefined) continue;
            credit(8);
            if (!expand) return;
            if (orderDroidBuild(d, DORDER_BUILD, kind, site.x, site.y)) {
                assignedSite[d.id]={x:site.x,y:site.y};
                managementSites[key] = gameTime;debug("LAB_RESOURCE@"+JSON.stringify([labApplied,kind]));
                remaining--;
                spend(d);
                break;
            }
        }
    }
}

function labProgress(){
    if(!labReceipts.length)return;
    const byId={};
    for(const d of enumDroid(me))byId[d.id]=d;
    for(const r of labReceipts){
        const d=byId[r.id];
        if(d)debug("LAB_POS@"+JSON.stringify({seq:r.seq,id:d.id,time:gameTime,
            x:d.x,y:d.y,order:d.order,action:d.action,lastFired:guns(d)?d.weapons[0].lastFired:0}));
    }
    labReceipts=[];
}
