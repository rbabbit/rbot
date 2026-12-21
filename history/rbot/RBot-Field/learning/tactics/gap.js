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
const plan=["R-Wpn-Flamer01Mk1","R-Wpn-Rocket03-HvAT","R-Struc-Factory-Upgrade01","R-Struc-Research-Upgrade02","R-Wpn-Flamer-Damage03","R-Cyborg-Metals03","R-Vehicle-Metals03","R-Wpn-Flamer-ROF01","R-Wpn-Flame2","R-Struc-Research-Upgrade04","R-Vehicle-Body05","R-Vehicle-Body11","R-Wpn-Flamer-Damage06","R-Struc-Factory-Upgrade04","R-Wpn-Flamer-ROF03","R-Struc-Power-Upgrade01c","R-Cyborg-Metals06","R-Vehicle-Metals06","R-Struc-Research-Upgrade07","R-Wpn-Plasmite-Flamer","R-Wpn-Flamer-Damage09","R-Vehicle-Metals09","R-Cyborg-Metals09"];
function manufacture(){
 for(const f of built(RESEARCH_LAB).filter(structureIdle)){
  for(const k of plan)if(!getResearch(k,me).done&&pursueResearch(f,k))break;
 }
 if(!componentAvailable("Flame1Mk1"))return;
 if(enumDroid(me).length>=112&&!componentAvailable("Rocket-BB"))return;
 for(const f of built(FACTORY).filter(structureIdle)){
  const w=componentAvailable("Rocket-BB")&&enumDroid(me).filter(x=>guns(x)&&x.weapons[0].id==="Rocket-BB").length<24?"Rocket-BB":["PlasmiteFlamer","Flame2","Flame1Mk1"].find(k=>componentAvailable(k));
  buildDroid(f,w,gameTime<260000?"Body1REC":["Body11ABT","Body5REC","Body1REC"],"wheeled01",0,0,w);
 }
 for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
  const w=componentAvailable("Cyb-Wpn-Thermite")?"Cyb-Wpn-Thermite":"CyborgFlamer01";
  buildDroid(f,w,"CyborgLightBody","CyborgLegs",0,0,w);
 }
}
// Probe the outside lane, widen a blocked seam, then bypass the army.
const row=goal.y<home.y?40:mapHeight-41;
const dir=Math.sign(goal.y-home.y);
const side=me===1?1:-1;
const edge=side===1?4:32;
const beyond=d=>(d.y-row)*dir;
let go=false,lane=edge+side*2,entered=false,hit=false,lastScan=0;
function drive(d,x,y){
 if(Math.hypot(d.x-x,d.y-y)>1.4)orderDroidLoc(d,DORDER_MOVE,x,y);
}
let cleared=false;
function swarm(){
 const army=enumDroid(me).filter(guns);
 if(!army.length)return;
 const foes=visible();
 const bases=foes.filter(e=>e.type===STRUCTURE&&(e.stattype===FACTORY||e.stattype===CYBORG_FACTORY));
 const wall=foes.filter(e=>e.type===STRUCTURE&&e.y===row);
 if(hit&&bases.length===0&&army.filter(d=>beyond(d)>15).length>24)cleared=true;
 const scouts=army.filter(d=>Math.abs(beyond(d))<6);
 if(!go&&((army.length>=135&&gameTime>360000)||gameTime>=410000)){go=true;debug("RAID "+gameTime+" "+army.length+" "+edge);}
 if(scouts.length&&gameTime>=lastScan+2100){
  lastScan=gameTime;
  let best=-Infinity,choice=lane;
  for(let i=1;i<=13;i++){
   const x=edge+side*i;
   if(!scouts.some(d=>distance(d,{x,y:row})<5))continue;
   const score=[x-1,x,x+1].reduce((n,c)=>n+(wall.some(w=>w.x===c)?0:4),0)
    -(wall.some(w=>w.x===x)?12:0)-i*.25-Math.abs(x-lane)*.4;
   if(score>best){best=score;choice=x;}
  }
  if(best>0&&choice!==lane){lane=choice;debug("OPEN "+gameTime+" "+lane);}
 }
 const block=wall.find(e=>e.x===lane);
 const through=army.filter(d=>beyond(d)>3);
 if(through.length&&!entered){entered=true;debug("ENTER "+gameTime+" "+through[0].x);}
 if(bases.some(e=>e.health<100)&&!hit){hit=true;debug("DAMAGE "+gameTime);}
 if(gameTime%14000<700)debug("WAVE "+gameTime+" "+army.length+" "+through.length+" "+bases.length+" "+lane+" "+wall.length+" "+(block?block.health:0)+" "+army.filter(x=>x.weapons[0].id==="Rocket-BB").length+" "+Math.max(...army.map(beyond)));
 for(const d of army){
  const z=beyond(d),offset=d.id%3-1;
  if(cleared){
   const t=nearest(bases,d)||nearest(foes,d);
   if(t)orderDroidObj(d,DORDER_ATTACK,t);
   else drive(d,6+(d.id%5)*6,6+((Math.floor(gameTime/22000)+d.id)%10)*15);
   continue;
  }
  if(!go){drive(d,edge+side*(1+d.id%10),row-dir*(18+d.id%9));continue;}
  if(z< -10){drive(d,lane+offset,row-dir*6);continue;}
  if(z<=0&&block){orderDroidObj(d,DORDER_ATTACK,block);continue;}
  if(z<15){drive(d,clamp(lane+offset,4,32),row+dir*18);continue;}
  const target=nearest(bases,d);
  if(target){orderDroidObj(d,DORDER_ATTACK,target);continue;}
  if(z<24){drive(d,edge+side*5,goal.y);continue;}
  const t=nearest(foes,d);
  if(t)orderDroidObj(d,DORDER_ATTACK,t);
  else drive(d,goal.x,goal.y);
 }
}
setTimer("manufacture",800);
setTimer("swarm",700);
