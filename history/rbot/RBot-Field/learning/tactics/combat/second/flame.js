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

// Dedicated mixed flamer rush for RO_1v1Full_FIX
const plan=["R-Wpn-Flamer01Mk1","R-Struc-Factory-Upgrade01","R-Struc-Research-Upgrade02","R-Wpn-Flamer-Damage03","R-Cyborg-Metals03","R-Vehicle-Metals03","R-Wpn-Flamer-ROF01","R-Wpn-Flame2","R-Struc-Research-Upgrade04","R-Vehicle-Body05","R-Vehicle-Body11","R-Wpn-Flamer-Damage06","R-Struc-Factory-Upgrade04","R-Wpn-Flamer-ROF03","R-Struc-Power-Upgrade01c","R-Cyborg-Metals06","R-Vehicle-Metals06","R-Struc-Research-Upgrade07","R-Wpn-Plasmite-Flamer","R-Wpn-Flamer-Damage09","R-Vehicle-Metals09","R-Cyborg-Metals09"];
function manufacture(){
 for(const f of built(RESEARCH_LAB).filter(structureIdle)){
  for(const k of plan)if(!getResearch(k,me).done&&pursueResearch(f,k))break;
 }
 if(!componentAvailable("Flame1Mk1"))return;
 for(const f of built(FACTORY).filter(structureIdle)){
  const w=["PlasmiteFlamer","Flame2","Flame1Mk1"].find(k=>componentAvailable(k));
  buildDroid(f,w,gameTime<260000?"Body1REC":["Body11ABT","Body5REC","Body1REC"],"wheeled01",0,0,w);
 }
 for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
  const w=componentAvailable("Cyb-Wpn-Thermite")?"Cyb-Wpn-Thermite":"CyborgFlamer01";
  buildDroid(f,w,"CyborgLightBody","CyborgLegs",0,0,w);
 }
}
let go=false;
function swarm(){
 const army=enumDroid(me).filter(guns);
 if(army.length>=84||gameTime>=225000)go=true;
 const foes=visible();
 const primary=foes.filter(e=>e.type===DROID||e.stattype===FACTORY||e.stattype===CYBORG_FACTORY);
 for(const d of army){
  const lane=(Math.floor(d.id/2)%9-4)*1.4;
  const target=nearest(primary,d);
  const obstacle=nearest(foes,d);
  const p=tile(go?span:25,lane);
  if(!go){if(distance(p,d)>3)orderDroidLoc(d,DORDER_MOVE,p.x,p.y);continue;}
  if(obstacle&&distance(obstacle,d)<9&&(!target||distance(obstacle,d)+1<distance(target,d))){
    if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,obstacle);
  }else if(target&&distance(target,d)<16){if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,target);}
  else if(foes.length&&depth(d)>span-16)orderDroidObj(d,DORDER_ATTACK,obstacle);
  else orderDroidLoc(d,DORDER_MOVE,p.x,p.y);
 }
}
setTimer("manufacture",800);
setTimer("swarm",700);
