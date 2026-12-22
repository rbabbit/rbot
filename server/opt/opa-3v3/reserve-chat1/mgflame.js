// Human opening reconstructed from 230630. Coordinates below are the south player's view.
const north=startPositions[me].y<mapHeight/2, X=x=>north?mapWidth-1-x:x,Y=y=>north?mapHeight-1-y:y;
const ready=k=>enumStruct(me,k).filter(s=>s.status===BUILT);
const army=()=>enumDroid(me).filter(u=>u.weapons.length);
const plan=['R-Wpn-Flamer01Mk1','R-Vehicle-Prop-Halftracks','R-Wpn-MG3Mk1','R-Vehicle-Body05','R-Struc-Research-Upgrade02','R-Cyborg-Metals01','R-Wpn-Flamer-Damage03','R-Struc-Factory-Upgrade01','R-Vehicle-Metals01','R-Cyborg-Metals02','R-Struc-Research-Upgrade03','R-Vehicle-Metals02','R-Wpn-MG-ROF01','R-Vehicle-Body11','R-Cyborg-Metals03','R-Wpn-Flamer-Damage04','R-Struc-Research-Upgrade04','R-Struc-Factory-Upgrade04','R-Wpn-MG-ROF02','R-Vehicle-Metals03','R-Struc-Research-Upgrade05','R-Wpn-Flame2','R-Sys-Sensor-Upgrade01','R-Cyborg-Metals04','R-Wpn-MG4','R-Vehicle-Metals04','R-Sys-Sensor-Upgrade02','R-Struc-Research-Upgrade06'];
let mg=0,fl=0,orders={},free=false;
function eventDroidBuilt(d){
 if(d.player!==me||!d.weapons.length)return;
 if(d.droidType===DROID_CYBORG)fl++;else mg++;
 if(fl+mg<3||mg+fl===6)debug("RUSHTYPE "+gameTime+" "+d.weapons[0].id);
}
function factory(){
 for(const l of ready(RESEARCH_LAB).filter(structureIdle)){
  for(const k of plan){
   if(getResearch(k,me).done)continue;
   if(gameTime<180000&&k==='R-Cyborg-Metals02')break;
   if(pursueResearch(l,k))break;
  }
 }
 if(gameTime>=13000&&componentAvailable('CyborgFlamer01'))
  for(const f of ready(CYBORG_FACTORY).filter(structureIdle))buildDroid(f,'Flamer','CyborgLightBody','CyborgLegs',0,0,'CyborgFlamer01');
 if(gameTime>=65000&&['HalfTrack','MG3Mk1','Body5REC'].every(x=>componentAvailable(x)))
  for(const f of ready(FACTORY).filter(structureIdle))buildDroid(f,'MG','Body5REC','HalfTrack',0,0,componentAvailable('MG4ROTARYMk1')?'MG4ROTARYMk1':'MG3Mk1');
}
function sensors(){
 if(gameTime<45000)return;
 for(const [x,y] of [[16,106],[16,79],[16,52],[27,51],[9,50]]){
  if(x!==16&&gameTime<210000)return;
  const s=enumStruct(me,'Sys-SensoTower02').find(q=>q.x===X(x)&&q.y===Y(y));
  if(s&&s.status===BUILT)continue;
  for(const u of enumDroid(me,DROID_CONSTRUCT))if(u.order!==DORDER_BUILD&&u.order!==DORDER_HELPBUILD){
   if(s)orderDroidObj(u,DORDER_HELPBUILD,s);else orderDroidBuild(u,DORDER_BUILD,'Sys-SensoTower02',X(x),Y(y));
  }
  return;
 }
}
function drive(u,x,y){
 const key=x*200+y;
 if(orders[u.id]===key&&u.order===DORDER_MOVE)return;
 if(orderDroidLoc(u,DORDER_MOVE,X(x),Y(y)))orders[u.id]=key;
}
function attack(){
 const all=army(),inside=all.filter(u=>Y(u.y)<40);
 if(gameTime%10000<1000)debug('RUSH '+[gameTime,mg,fl,all.length,inside.length,all.filter(u=>Y(u.y)<52).length].join(' '));
 if(gameTime<187000)return;
 const targets=enumRange(X(18),Y(19),48,ENEMIES,true).filter(e=>e.type===STRUCTURE&&[FACTORY,CYBORG_FACTORY,RESOURCE_EXTRACTOR,POWER_GEN,HQ].includes(e.stattype));
 const factories=targets.filter(t=>t.stattype===FACTORY||t.stattype===CYBORG_FACTORY);
 const raiders=enumRange(X(18),Y(120),27,ENEMIES,true).filter(e=>e.type===DROID&&!e.isVTOL&&e.weapons.length);
 const stragglers=enumRange(X(18),Y(19),48,ENEMIES,true).filter(e=>e.type===DROID&&e.droidType===DROID_CONSTRUCT);
 for(const u of all){
  let y=Y(u.y),x=X(u.x);
  if(raiders.length&&y>58){
   const t=raiders.slice().sort((a,b)=>Math.hypot(a.x-u.x,a.y-u.y)-Math.hypot(b.x-u.x,b.y-u.y))[0];
   orderDroidObj(u,DORDER_ATTACK,t);orders[u.id]=0;continue;
  }
  if(gameTime<220000){drive(u,16,76);continue;}
  if(gameTime<287000){drive(u,29,40);continue;}
  if(y>49){drive(u,29,43);continue;}
  if(gameTime<355000){drive(u,28,6);continue;}
  if(y>=38&&gameTime<530000){drive(u,28,17);continue;}
  const pool=factories.length?factories:stragglers.length?stragglers:targets;
  if(!pool.length){drive(u,18,16);continue;}
  let best=null,cost=Infinity;
  for(const f of pool){
   const v=(f.x-u.x)**2+(f.y-u.y)**2+(f.stattype===FACTORY?0:90);
   if(v<cost){cost=v;best=f;}
  }
  if(orders[u.id]!==-best.id||u.order!==DORDER_ATTACK){orderDroidObj(u,DORDER_ATTACK,best);orders[u.id]=-best.id;}
 }
}
setTimer("factory",500);setTimer("sensors",1200);setTimer("attack",1000);
