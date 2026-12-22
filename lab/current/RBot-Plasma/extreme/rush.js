// Fortified VTOL camper | Warzone 2100 4.7.0 | high-oil, T1, full-base 1v1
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


const topics="Struc-VTOLFactory Vehicle-Prop-VTOL Struc-VTOLPad Wpn-Bomb01 Defense-HardcreteGate Defense-WallTower02 Defense-WallUpgrade03 Struc-Factory-Upgrade01 Struc-Research-Upgrade02 Vehicle-Engine03 Defense-WallTower06 Vehicle-Prop-Hover Struc-VTOLFactory Vehicle-Prop-VTOL Struc-VTOLPad Wpn-Bomb01 Wpn-Rocket-Damage05 Wpn-Cannon-Damage03 Defense-WallUpgrade05 Struc-Research-Upgrade04 Wpn-Flamer-Damage03 Wpn-Bomb03 Defense-WallTower06 Defense-WallUpgrade03 Struc-Factory-Upgrade04 Wpn-Flamer-Damage05 Wpn-Bomb04 Struc-Power-Upgrade01 Wpn-Bomb-Damage03 Struc-VTOLPad-Upgrade03 Wpn-Rocket-Damage05 Defense-WallTower-HvyA-Trocket Struc-Research-Upgrade07 Wpn-Bomb05 Struc-Power-Upgrade01c Wpn-Rocket-ROF03 Wpn-Rocket-Accuracy02 Defense-WallUpgrade06 Struc-VTOLPad-Upgrade06".split(" ").map(k=>"R-"+k);
function manage(){
 for(const lab of built(RESEARCH_LAB).filter(structureIdle)){
  for(const k of topics)if(!getResearch(k,me).done&&pursueResearch(lab,k))break;
 }
 let trucks=enumDroid(me,DROID_CONSTRUCT).length;
 for(const f of built(FACTORY).filter(structureIdle)){
  if(trucks>=15)break;
  if(buildDroid(f,"Engineer","Body1REC","wheeled01",0,0,"Spade1Mk1"))trucks++;
 }
 const bomb=["Bomb5-VTOL-Plasmite","Bomb4-VTOL-HvyINC","Bomb3-VTOL-LtINC","Bomb1-VTOL-LtHE"].find(k=>componentAvailable(k));
 if(bomb&&built("A0VtolPad").length)
  for(const f of built("A0VTolFactory1").filter(structureIdle))
   if(spare()>150)buildDroid(f,bomb,"Body1REC","V-Tol",0,0,bomb);
}
// Seal the whole floor of the valley. Reserve gate lanes for returning builders.
const sign=Math.sign(uy), front=home.y+sign*26;
const barrier=[], tasks={};
for(let x=4;x<=32;x++){
 const kind=[7,8,28,29].includes(x)?"A0HardcreteMk1Gate":x%3===0?"WallTower02":"A0HardcreteMk1Wall";
 barrier.push({x:x,y:front,kind:kind});
}
barrier.sort((a,b)=>Math.abs(a.x-18)-Math.abs(b.x-18));
function fortify(){
 const workers=enumDroid(me,DROID_CONSTRUCT);
 const busy=d=>[DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR].includes(d.order);
 const idle=workers.filter(d=>!busy(d));
 if(!idle.length)return;
 let funds=spare();
 const own=enumStruct(me);
 const at={};
 for(const s of own)at[s.y*mapWidth+s.x]=s;
 function place(k,x,y){
  if(!idle.length)return;
  const key=y*mapWidth+x,s=at[key];
  if(s&&s.status===BUILT)return;
  if(workers.some(d=>tasks[key]===d.id&&busy(d)))return;
  if(!s&&(funds<60||!isStructureAvailable(k,me)))return;
  const d=nearest(idle,{x:x,y:y});
  if(s?orderDroidObj(d,DORDER_HELPBUILD,s):orderDroidBuild(d,DORDER_BUILD,k,x,y)){
   tasks[key]=d.id;idle.splice(idle.indexOf(d),1);funds-=60;
  }
 }
 for(const cell of barrier)place(cell.kind,cell.x,front);
 for(const s of own.filter(s=>s.status===BUILT&&s.health<96).sort((a,b)=>a.health-b.health)){
  if(idle.length<=3)break;
  const d=nearest(idle,s);
  if(orderDroidObj(d,DORDER_REPAIR,s))idle.splice(idle.indexOf(d),1);
 }
 function make(k,n,row,cols,step){
  if(!isStructureAvailable(k,me))return;
  const count=enumStruct(me,k).length;
  for(let i=count;i<Math.min(count+3,n)&&idle.length&&funds>250;i++){
   const p={x:Math.round(18+((i*5)%cols-(cols-1)/2)*step),y:home.y+sign*(row+Math.floor(i/cols)*step)};
   const d=nearest(idle,p),loc=pickStructLocation(d,k,p.x,p.y);
   if(loc&&distance(loc,p)<10&&(front-loc.y)*sign>1&&orderDroidBuild(d,DORDER_BUILD,k,loc.x,loc.y)){
    idle.splice(idle.indexOf(d),1);funds-=160;
   }
  }
 }
 make("A0VTolFactory1",5,10,6,4);
 make("A0VtolPad",8,14,12,2);
 // Interlocking hardpoints behind the wall and along the factory approaches.
 const launcher=isStructureAvailable("WallTower-HvATrocket",me)?"WallTower-HvATrocket":"WallTower06";
 for(let i=0;i<29&&idle.length;i++){
  const x=4+((i*11+14)%29);
  if([7,8,28,29].includes(x))continue;
  place("WallTower02",x,front-sign*2);
  place(launcher,x,front-sign*4);
 }
 make("A0VtolPad",38,14,12,2);
 make(launcher,60,7,12,2);
 for(const d of idle)if((d.y-front)*sign>=-1&&d.order!==DORDER_MOVE)orderDroidLoc(d,DORDER_MOVE,18,front-sign*7);
}
let sorties=0;
function bombRun(){
 const planes=enumDroid(me).filter(d=>d.isVTOL);
 const enemies=visible();
 const forces=enemies.filter(e=>e.type===DROID&&guns(e));
 const buildings=enemies.filter(e=>e.type===STRUCTURE);
 const plants=buildings.filter(s=>[FACTORY,CYBORG_FACTORY,POWER_GEN].includes(s.stattype));
 const priority=forces.length?forces:plants.length?plants:buildings;
 for(const d of planes){
  if(d.weapons[0].armed!==100||d.order===DORDER_ATTACK)continue;
  if(priority.length){
   const t=priority[Math.floor(d.id/2)%priority.length];
   if(orderDroidObj(d,DORDER_ATTACK,t))sorties++;
  }else if(d.order!==DORDER_MOVE){
   const p=tile(span+(d.id%5-2)*5,(d.id%9-4)*3);
   orderDroidLoc(d,DORDER_MOVE,p.x,p.y);
  }
 }
}
function monitor(){
 const wall=enumStruct(me).filter(s=>s.y===front&&s.status===BUILT);
 debug("FORT "+[Math.floor(gameTime/1000),wall.length,built("A0HardcreteMk1Gate").length,built(DEFENSE).filter(s=>Math.abs(s.y-home.y)<=20).length,visible().filter(e=>e.type===DROID&&(e.y-front)*sign<0).length].join(" "));
 debug("CAMP "+[Math.floor(gameTime/1000),built("A0VTolFactory1").length,built("A0VtolPad").length,built(DEFENSE).length,enumDroid(me).filter(d=>d.isVTOL).length,sorties,visible().filter(e=>e.type===DROID&&depth(e)<42).length].join(" "));
}
setTimer("manage",900);
setTimer("fortify",900);
setTimer("bombRun",800);
setTimer("monitor",10000);
