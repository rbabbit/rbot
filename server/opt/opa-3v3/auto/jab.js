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

// Replay-inspired screen, feigned withdrawal and bombardment. No enemy data beyond vision.
function eventDroidBuilt(d){if(d.player===me&&guns(d))debug("JUNIT "+gameTime+" "+d.weapons[0].id);}
let cars=0,borgs=0,volleys=0;
function supply(){
 for(const lab of built(RESEARCH_LAB).filter(structureIdle)){
  for(const k of route){const r=getResearch(k,me);if(r&&!r.done&&pursueResearch(lab,k))break;}
 }
 if(gameTime<18000)return;
 for(const f of built(FACTORY).filter(structureIdle)){
  let w=cars<35&&cars%10<5?"MG2Mk1":cars<50?"Rocket-Pod":
   volleys>=35&&volleys%3===0&&componentAvailable("Rocket-LtA-T")?"Rocket-LtA-T":"Rocket-MRL";
  if(!componentAvailable(w))w="Rocket-Pod";
  if(buildDroid(f,w,componentAvailable("Body2SUP")?"Body2SUP":"Body1REC","HalfTrack",0,0,w)){
   cars++;if(w==="Rocket-MRL"||w==="Rocket-LtA-T")volleys++;
  }
 }
 for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
  if(borgs>=43&&gameTime<460000)break;
  const w=borgs<43?"CyborgFlamer01":borgs%4===0?"CyborgRocket":"CyborgChaingun";
  if(buildDroid(f,w,"CyborgLightBody","CyborgLegs",0,0,w))borgs++;
 }
}
const sign=Math.sign(uy),line=sign>0?mapHeight-41:40;
function steer(d,x,y){
 const spot={x:clamp(Math.round(x),4,32),y:clamp(Math.round(y),4,mapHeight-5)};
 if(distance(d,spot)>1.5)orderDroidLoc(d,DORDER_MOVE,spot.x,spot.y);
}
function press(){
 const force=enumDroid(me).filter(guns),targets=visible(),units=targets.filter(e=>e.type===DROID&&guns(e));
 const close=units.filter(e=>(e.y-line)*sign < -6);
 const t=gameTime/1000;
 if(Math.floor(t)%30===0)debug("JAB "+[t,cars,borgs,volleys,force.length,close.length]);
 const push=t>=432, pull=t>282&&t<345;
 const front=targets.filter(e=>e.type===STRUCTURE&&(e.y-line)*sign<5);
 for(const d of force){
  const w=d.weapons[0].id, fire=w==="CyborgFlamer01",mrl=w==="Rocket-MRL";
  const x=5+(Math.floor(d.id/2)%27),row=Math.floor(d.id/54)%3;
  const threat=nearest(close,d),unit=nearest(units,d),wall=nearest(front,d);
  const target=threat||((fire||!wall||unit&&distance(d,unit)<distance(d,wall))&&unit?unit:wall)||nearest(targets,d);
  const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  if(t<170&&!close.length){steer(d,x,line-sign*(34+row));continue;}
  if(pull&&(!threat||distance(d,threat)>range)){steer(d,x,line-sign*(22+row+(mrl?5:0)));continue;}
  if(!push&&!threat&&!mrl){steer(d,x,line-sign*(9+row));continue;}
  if(target&&(distance(d,target)<=range+.5||threat&&distance(d,threat)<15||push&&distance(d,target)<16)){
   orderDroidObj(d,DORDER_ATTACK,target);continue;
  }
  if(!push){steer(d,x,line-sign*((t<282?10:9)+row+(mrl?4:0)));continue;}
  if(fire&&wall){orderDroidObj(d,DORDER_ATTACK,wall);continue;}
  if(mrl&&unit&&distance(d,unit)<14){orderDroidObj(d,DORDER_ATTACK,unit);continue;}
  if(mrl&&front.length){orderDroidObj(d,DORDER_ATTACK,wall);continue;}
  steer(d,x,goal.y);
 }
}
setTimer("supply",600);
setTimer("press",1000);
const route=["R-Cyborg-Metals01", "R-Vehicle-Metals01", "R-Struc-Research-Upgrade02", "R-Wpn-Rocket-Damage02", "R-Struc-Factory-Upgrade01", "R-Struc-RepairFacility", "R-Wpn-Rocket02-MRL", "R-Vehicle-Metals02", "R-Struc-Research-Upgrade03", "R-Wpn-Rocket-Damage03", "R-Wpn-Rocket-ROF01", "R-Cyborg-Metals02", "R-Wpn-Rocket01-LtAT", "R-Vehicle-Metals03", "R-Struc-Research-Upgrade04", "R-Cyborg-Metals03", "R-Wpn-Rocket-ROF02", "R-Vehicle-Body02", "R-Wpn-Rocket-Damage04", "R-Wpn-Rocket-Accuracy01", "R-Struc-Research-Upgrade05", "R-Struc-Power-Upgrade01", "R-Wpn-Rocket-Damage05", "R-Wpn-Rocket-ROF03", "R-Wpn-Rocket-Accuracy02", "R-Struc-Power-Upgrade01b", "R-Struc-Research-Upgrade06", "R-Wpn-Rocket02-MRLHvy", "R-Wpn-Rocket-Damage08", "R-Vehicle-Metals06", "R-Cyborg-Metals06"];
