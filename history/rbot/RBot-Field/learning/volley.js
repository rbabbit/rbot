// Volley Cannon III - Warzone 2100 4.7.0. Direct-fire cannons and cyborgs for high oil 1v1.
// Only target objects in our team's sight. Enemy start is a rally waypoint.
const baseTile=startPositions[me], enemyTile=startPositions[1-me];
const wave=68;
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const ready=k=>enumStruct(me,k).filter(s=>s.status===BUILT);
const balance=()=>playerPower(me)-queuedPower(me);
const enemies=()=>enumRange(baseTile.x,baseTile.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true);
function best(arr,key){
 let result,score=Infinity;
 for(const x of arr){const v=key(x);if(v<score){score=v;result=x;}}
 return result;
}
function step(a,b,n){
 const scale=n/Math.max(1,dist(a,b));
 return {x:Math.min(mapWidth-3,Math.max(2,Math.round(a.x+(b.x-a.x)*scale))),
         y:Math.min(mapHeight-3,Math.max(2,Math.round(a.y+(b.y-a.y)*scale)))};
}
const rally=step(baseTile,enemyTile,18);
let advance=false;
function buildBase(d,oil){
 const plan=[["A0PowerGenerator",Math.ceil(oil/4)],["A0LightFactory",2],
   ["A0ResearchFacility",3],["A0RepairCentre3",1],["A0LightFactory",oil>=8?3:2],
   ["A0ResearchFacility",oil>=9?4:3],["A0RepairCentre3",2]];
 for(const [k,n] of plan){
  if(ready(k).length>=n||!isStructureAvailable(k,me))continue;
  const incomplete=enumStruct(me,k).find(s=>s.status!==BUILT);
  if(incomplete)return orderDroidObj(d,DORDER_HELPBUILD,incomplete);
  const center=k==="A0RepairCentre3"?rally:baseTile;
  const p=pickStructLocation(d,k,center.x,center.y);
  if(p&&orderDroidBuild(d,DORDER_BUILD,k,p.x,p.y))return true;
 }
 for(const [k,mod] of [[POWER_GEN,"A0PowMod1"],[FACTORY,"A0FacMod1"],[RESEARCH_LAB,"A0ResearchModule1"]]){
  if(!isStructureAvailable(mod,me)||balance()<160)continue;
  const s=ready(k).find(x=>x.modules<1);
  if(s&&orderDroidBuild(d,DORDER_BUILD,mod,s.x,s.y))return true;
 }
 return false;
}
function economy(){
 const trucks=enumDroid(me,DROID_CONSTRUCT).sort((a,b)=>a.id-b.id);
 const oil=ready(RESOURCE_EXTRACTOR).length;
 const spots=derrickPositions.filter(o=>!enumRange(o.x,o.y,1,ALL_PLAYERS,true)
    .some(s=>s.type===STRUCTURE&&s.stattype===RESOURCE_EXTRACTOR)
    &&!enumRange(o.x,o.y,8,ENEMIES,true).length);
 for(const d of trucks){
  if(d.order===DORDER_BUILD||d.order===DORDER_HELPBUILD)continue;
  if(oil>=5&&(d===trucks[0]||d===trucks[1])&&buildBase(d,oil))continue;
  if(oil>=8&&d!==trucks[trucks.length-1])continue;
  const site=best(spots.filter(o=>droidCanReach(d,o.x,o.y)),o=>dist(o,d)-0.25*dist(o,baseTile));
  if(site&&orderDroidBuild(d,DORDER_BUILD,"A0ResourceExtractor",site.x,site.y))spots.splice(spots.indexOf(site),1);
  else if(oil<5)buildBase(d,oil);
 }
}
const topics=[
 "R-Struc-Factory-Upgrade01",
 "R-Struc-Research-Upgrade02",
 "R-Wpn-Cannon-Damage01",
 "R-Cyborg-Metals01",
 "R-Struc-RepairFacility",
 "R-Wpn-Cannon-Damage02",
 "R-Wpn-Cannon-Accuracy01",
 "R-Wpn-Cannon4AMk1",
 "R-Struc-Research-Upgrade03",
 "R-Struc-Factory-Upgrade04",
 "R-Cyborg-Metals03",
 "R-Vehicle-Metals03",
 "R-Vehicle-Body05",
 "R-Wpn-Cannon-Damage04",
 "R-Wpn-Cannon2Mk1",
 "R-Cyborg-Hvywpn-HPV",
 "R-Wpn-Cannon-ROF01",
 "R-Wpn-Cannon-Accuracy02",
 "R-Struc-Power-Upgrade01",
 "R-Wpn-Cannon-Damage06",
 "R-Wpn-Cannon-ROF03",
 "R-Vehicle-Metals06",
 "R-Cyborg-Metals06",
 "R-Struc-Factory-Upgrade07",
 "R-Wpn-Cannon-Damage09",
 "R-Wpn-Cannon-ROF05"
];
function manufacture(){
 let money=balance(),trucks=enumDroid(me,DROID_CONSTRUCT).length;
 for(const lab of ready(RESEARCH_LAB).filter(structureIdle)){
  if(money<140)break;
  for(const tech of topics){
   const research=getResearch(tech,me);
   if(research&&!research.done&&pursueResearch(lab,tech)){money-=95;break;}
  }
 }
 for(const f of ready(FACTORY).filter(structureIdle)){
  if(money<85)break;
  if(trucks<4){
   if(buildDroid(f,"Builder","Body1REC","wheeled01",0,0,"Spade1Mk1")){trucks++;money-=85;}
   continue;
  }
  const turret=["Cannon4AUTOMk1","Cannon1Mk1","Cannon2A-TMk1","MG2Mk1","MG1Mk1"];
  if(buildDroid(f,"Line",["Body5REC","Body1REC"],["HalfTrack","wheeled01"],0,0,turret))money-=170;
 }
 for(const f of ready(CYBORG_FACTORY).filter(structureIdle)){
  if(money<150)break;
  if(buildDroid(f,"Screen","CyborgHeavyBody","CyborgLegs",0,0,["Cyb-Hvywpn-HPV","Cyb-Hvywpn-Mcannon"])||
     buildDroid(f,"Screen","CyborgLightBody","CyborgLegs",0,0,["CyborgCannon","CyborgChaingun"]))money-=90;
 }
}
// Scout the oil fields and the perimeter after reaching the other base.
// Each scout keeps its assignment until it reaches it or receives a new sector.
let sweeping=false;
const patrolSites=derrickPositions.map(o=>({x:o.x,y:o.y}));
for(let x=6;x<mapWidth;x+=12)for(let y=6;y<mapHeight;y+=12)patrolSites.push({x,y});
function sweep(d){
 const idx=(d.id*7+Math.floor(gameTime/32000))%patrolSites.length;
 for(let j=0;j<patrolSites.length;j++){
  const q=patrolSites[(idx+j)%patrolSites.length];
  if(droidCanReach(d,q.x,q.y)){
   if(dist(d,q)>3)orderDroidLoc(d,DORDER_SCOUT,q.x,q.y);
   return;
  }
 }
}
// Range is measured in world units by the engine, and tiles by the AI.
function reach(d){
 const w=d.weapons[0], spec=Stats.Weapon[w.fullname];
 return spec && spec.MaxRange ? spec.MaxRange/128 : 5;
}
function lane(pos,id,width){
 const offset=(Math.floor(id/2)%11-5)*width;
 return {x:Math.max(3,Math.min(mapWidth-4,Math.round(pos.x+offset))),y:pos.y};
}
// Use only our own casualties and visible enemy units. Keep timestamps, never destroyed objects.
let casualties=[], rotateAt=0, regroupUntil=0, retreatLine=null;
let assignments={};
function eventDestroyed(obj){
 if(obj.player===me && obj.type===DROID && obj.weapons.length &&
    obj.order!==DORDER_RECYCLE) casualties.push(gameTime);
}
function formUp(d,point){
 if(dist(d,point)<2 || !droidCanReach(d,point.x,point.y)){
  // Cancel a stale pursuit even when the unit is already on its assigned tile.
  if(d.order===DORDER_ATTACK || d.order===DORDER_SCOUT || d.order===DORDER_MOVE)
   orderDroid(d,DORDER_STOP);
  return;
 }
 orderDroidLoc(d,DORDER_MOVE,point.x,point.y);
}
function classify(e){
 const armed=e.weapons && e.weapons.length>0;
 const id=armed?e.weapons[0].id:"";
 const rocket=/Rocket|Hvywpn-TK|Atmiss/i.test(id);
 const salvo=/Rocket-MRL/.test(id);
 const factory=e.type===STRUCTURE && [FACTORY,CYBORG_FACTORY].includes(e.stattype);
 const rank=salvo?0:rocket?2:armed?9:factory?12:15;
 // Approximate shots needed. Extra guns may still fire if no other targets are in range.
 const quota=e.type===STRUCTURE?14:Math.max(2,Math.ceil(e.health*(rocket ? .07 : .05)));
 return {e,armed,rank,quota,assigned:0};
}
function fight(){
 const all=enumDroid(me);
 const repair=ready("A0RepairCentre3").length>0;
 const visible=enemies().filter(x=>x.type!==DROID||!isVTOL(x));
 const targets=visible.map(classify);
 const threats=targets.filter(a=>a.armed);
 const danger=threats.some(a=>dist(a.e,baseTile)<24);
 casualties=casualties.filter(t=>gameTime-t<12000);
 const retiring=new Set();
 // Do not skip the rest of the army's orders while replacing older tanks.
 if(!danger&&casualties.length<4&&gameTime>=rotateAt&&all.length>=143&&
    componentAvailable("Cannon4AUTOMk1")&&ready(FACTORY).length>=3&&
    balance()>550&&!all.some(d=>d.order===DORDER_RECYCLE)){
  const old=all.filter(d=>d.weapons.length&&d.weapons[0].id==="Cannon1Mk1"&&
   d.order!==DORDER_RTR&&!threats.some(a=>dist(d,a.e)<16))
   .sort((a,b)=>dist(a,baseTile)-dist(b,baseTile));
  for(const d of old.slice(0,4)){
   if(orderDroid(d,DORDER_RECYCLE))retiring.add(d.id);
  }
  rotateAt=gameTime+12000;
 }
 const army=[];
 for(const d of all){
  if(!d.weapons.length||!d.canHitGround||retiring.has(d.id)||d.order===DORDER_RECYCLE)continue;
  if(repair&&d.order===DORDER_RTR&&d.health<93)continue;
  if(repair&&d.health<(danger?40:62)&&orderDroid(d,DORDER_RTR))continue;
  army.push(d);
 }
 if(!army.length){advance=false;sweeping=false;assignments={};regroupUntil=0;return;}
 army.sort((a,b)=>dist(a,enemyTile)-dist(b,enemyTile));
 const core=army[Math.floor(army.length*.32)];
 const front=army[Math.floor(army.length*.12)];
 const nearby=threats.filter(a=>dist(a.e,front)<16);
 const support=army.filter(d=>dist(d,front)<12).length;
 const pressured=nearby.length>support*1.2 || casualties.length>=Math.max(6,Math.ceil(support*.2));
 // Keep one fallback line for the whole regroup, instead of moving the goal every tick.
 if(!danger&&nearby.length&&pressured&&gameTime>=regroupUntil&&dist(front,baseTile)>30){
  retreatLine=step(front,baseTile,10);
  regroupUntil=gameTime+8500;
 }
 if(danger)regroupUntil=0;
 const regroup=gameTime<regroupUntil;
 const longGuns=army.filter(d=>reach(d)>=9).length;
 if(!regroup&&army.length>=wave&&support>=24&&(longGuns>=36||gameTime>680000))advance=true;
 if(army.length<32)advance=false;
 if(advance&&dist(core,enemyTile)<14)sweeping=true;
 if(army.length<24)sweeping=false;
 const aim=best(threats.map(a=>a.e),e=>dist(core,e))||best(visible,e=>dist(core,e))||enemyTile;
 const contact=threats.length>0&&dist(core,aim)<=10;
 const center=danger?step(baseTile,aim,Math.min(12,dist(baseTile,aim))):
   regroup?retreatLine:!advance?step(rally,enemyTile,8):
   contact?core:step(core,aim,Math.min(4,dist(core,aim)));
 const next={};
 // Long guns choose rocket targets first. Short guns deal with the screen.
 const line=army.map(d=>({d,range:reach(d)})).sort((a,b)=>b.range-a.range||a.d.id-b.d.id);
 for(const {d,range} of line){
  const last=assignments[d.id];
  let chosen=null,score=Infinity,nearest=Infinity;
  for(const a of targets){
   const dx=d.x-a.e.x,dy=d.y-a.e.y,dd=dx*dx+dy*dy;
   if(a.armed)nearest=Math.min(nearest,dd);
   if(dd>range*range)continue;
   const extra=Math.max(0,a.assigned-a.quota+1);
   const sticky=last===a.e.id&&d.order===DORDER_ATTACK;
   const cost=a.rank+a.e.health*.033+dd*.01+extra*3-(sticky?1.8:0);
   if(cost<score){score=cost;chosen=a;}
  }
  const fired=d.weapons[0].lastFired;
  const recent=fired>0&&gameTime-fired<750;
  const stranded=dist(core,enemyTile)-dist(d,enemyTile)>8&&nearby.length>0;
  const crowded=nearest<(range-1.5)**2;
  const fallingBack=regroup&&dist(d,baseTile)>dist(center,baseTile)+2;
  if(!danger&&dist(d,baseTile)>17&&(fallingBack||stranded||
     (!repair&&d.health<48)||(crowded&&recent))){
   formUp(d,lane(step(d,baseTile,4),d.id,.45));
   continue;
  }
  if(chosen){
   const id=chosen.e.id;
   if((last===id&&d.order===DORDER_ATTACK)||orderDroidObj(d,DORDER_ATTACK,chosen.e)){
    next[d.id]=id;
    chosen.assigned++;
    continue;
   }
  }
  if(sweeping&&!visible.length&&!regroup){sweep(d);continue;}
  const point=range<7&&advance&&!regroup&&!danger?step(center,aim,2):center;
  formUp(d,lane(point,d.id,1.35));
 }
 assignments=next;
}
setTimer("economy",1200);
setTimer("manufacture",1100);
setTimer("fight",500);

