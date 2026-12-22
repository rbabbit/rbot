// One local coin toss per match. Do not consume the network simulation RNG.
let cannonChoice="",brandActive=false,cannonSince=0,rocketOverride=false;
function chooseCannon(foes){
 if(rocketOverride||phase||siege)return;
 let cannons=0,rockets=0;
 for(const e of foes){
  if(e.type!==DROID||!guns(e)||e.isVTOL)continue;
  const w=e.weapons[0].id;
  if(/^Cannon/.test(w)&&depth(e)<span*.56)cannons++;
  if(/^(Rocket|Missile|Lancer)/i.test(w)&&e.canHitGround)rockets++;
 }
 if(missiles||rockets>=3&&rockets>=cannons){
  rocketOverride=true;brandActive=false;debug("ROCKET_PRIORITY "+[gameTime,rockets]);return;
 }
 if(cannonChoice)return;
 if(cannons<3||firstLine){cannonSince=0;return}
 if(!cannonSince)cannonSince=gameTime;
 if(gameTime-cannonSince<6000)return;
 cannonChoice=Math.random()<0.5?"Brandox3":"Classic";
 brandActive=cannonChoice==="Brandox3";
 debug("CANNON_CHOICE "+[gameTime,cannonChoice,cannons,rockets]);
}
function brandBuild(units,funds){
 let crews=enumDroid(me,DROID_REPAIR).length+built(CYBORG_FACTORY).filter(f=>!structureIdle(f)).length,workers=enumDroid(me,DROID_CONSTRUCT).length;
 const gun=["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon4AUTOMk1","Cannon2A-TMk1","Cannon1Mk1"].find(k=>componentAvailable(k));
 if(!gun||!componentAvailable("Body5REC")||!componentAvailable("HalfTrack"))return;
 for(const f of built(FACTORY).filter(structureIdle)){
  if(funds<125)break;
  if(workers<4&&gameTime>=nextTruck&&buildDroid(f,"Builder","Body5REC","HalfTrack",0,0,"Spade1Mk1")){
   nextTruck=gameTime+9000;workers++;funds-=120;continue;
  }
  const body=gun!=="Cannon1Mk1"&&componentAvailable("Body11ABT")?"Body11ABT":"Body5REC";
  if(buildDroid(f,"Line "+gun,body,"HalfTrack",0,0,gun))funds-=210;
 }
 for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
  if(funds<120||crews>=10||units.length>=140||!componentAvailable("CyborgRepair"))break;
  if(buildDroid(f,"Mechanic","CyborgLightBody","CyborgLegs",0,0,"CyborgRepair")){crews++;funds-=90}
 }
}
const brandHurt=new Set();
let brandHeals=0,brandCharge=false;
function brandAdvance(units,foes){
 const t=Math.floor(gameTime/1000),i=Math.min(brandRoute.length-1,Math.floor(t/10)+1);
 const army=units.filter(d=>guns(d)&&d.canHitGround&&!d.isVTOL&&d.order!==DORDER_RECYCLE);
 const crews=enumDroid(me,DROID_REPAIR),bays=built(repairBay).length;
 const threats=foes.filter(e=>e.type===DROID&&guns(e)&&depth(e)<30);
 sample5(army,foes.filter(guns));
 if(brandCharge&&army.length<52&&t<1000)brandCharge=false;
 if(!brandCharge&&(army.length>=74||t>=1000)){brandCharge=true;debug("BRAND_PATROL "+gameTime)}
 const south=home.y>goal.y;
 const point=(x,y)=>({x:south?x:mapWidth-1-x,y:south?y:mapHeight-1-y});
 const [,lane,rank]=brandRoute[i],finish=i===brandRoute.length-1;
 const line=brandCharge?(finish?12:rank):117;
 const wounded=army.filter(d=>d.health<85&&d.order!==DORDER_RTR);
 for(const m of crews){
  const patient=nearest(wounded,m);
  const p=patient&&distance(m,patient)<9?patient:point((brandCrew[i][1]||16)+m.id%5-2,Math.max(line+7,brandCrew[i][3]||86));
  if(distance(m,p)>4&&m.order!==DORDER_MOVE)move(m,p);
 }
 if(gameTime%30000<500)debug("BRAND "+[gameTime,army.length,crews.length,bays,brandHeals,line,killed,losses]);
 for(const d of army){
  if(d.health<70)brandHurt.add(d.id);
  if(d.health>95&&brandHurt.delete(d.id))brandHeals++;
  if(d.order===DORDER_RTR&&bays&&d.health<99)continue;
  if(d.health<75){
   if(bays&&orderDroid(d,DORDER_RTR))continue;
   const medic=nearest(crews,d);
   if(medic){if(distance(d,medic)>4)move(d,medic);continue}
  }
  let target=null,best=Infinity;
  for(const e of threats.length?threats:foes){
   const gap=distance(d,e);
   if(!finish&&!threats.length&&gap>8.8)continue;
   const cost=gap+e.health*.035+(e.type===STRUCTURE?2:0)+(guns(e)?0:4);
   if(cost<best){target=e;best=cost}
  }
  if(target&&(threats.length||finish||distance(d,target)<9)){
   if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,target);
   continue;
  }
  const p=point(clamp(lane+d.id%15-7,4,32),line+d.id%5);
  if(d.order===DORDER_PATROL&&Math.abs(d.y-p.y)<9)continue;
  if(distance(d,p)>3)orderDroidLoc(d,brandCharge?DORDER_PATROL:DORDER_MOVE,p.x,p.y);
 }
}
