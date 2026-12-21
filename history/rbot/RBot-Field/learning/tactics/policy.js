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
