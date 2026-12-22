const south=startPositions[me].y>mapHeight/2;
const Y=y=>south?y:mapHeight-1-y;
const complete=k=>enumStruct(me,k).filter(s=>s.status===BUILT);
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const near=(a,p)=>a.reduce((q,e)=>!q||dist(e,p)<dist(q,p)?e:q,null);
const hp={},made={},pending={};
let healed=0;
tech.unshift("R-Vehicle-Prop-Halftracks","R-Wpn-Flamer01Mk1","R-Wpn-Cannon1Mk1","R-Defense-Pillbox01");
tech.splice(11,0,"R-Defense-Pillbox04","R-Defense-Pillbox05","R-Sys-Sensor-Tower02");
tech.splice(19,0,"R-Sys-MobileRepairTurret01");
function factory(){
 const sec=gameTime/1000;
 for(const l of complete(RESEARCH_LAB).filter(structureIdle)){
  for(const id of tech)if(!getResearch(id,me).done&&pursueResearch(l,id))break;
 }
 let workers=enumDroid(me,DROID_CONSTRUCT).length;
 for(const [i,kind] of [FACTORY,CYBORG_FACTORY,VTOL_FACTORY].entries()){
  const queue=jobs[i];
  for(const f of complete(kind).filter(structureIdle)){
   if(i===0&&workers<4&&sec>110&&buildDroid(f,"Builder","Body1REC","HalfTrack",0,0,"Spade1Mk1")){workers++;continue}
   let at=queue.findIndex(([t,b,p,w])=>t<=sec+(i===1?15:b==="Body1REC"?15:35)&&componentAvailable(b)&&componentAvailable(p)&&componentAvailable(w));
   let a=queue[at];
   if(!a&&i===0&&sec>250&&enumDroid(me).length<128){
    const w=["Laser4-PlasmaCannon","Cannon4AUTOMk1","Cannon2A-TMk1","Cannon1Mk1"].find(k=>componentAvailable(k));
    if(w)a=[0,componentAvailable("Body11ABT")?"Body11ABT":"Body5REC","HalfTrack",w];
   }
   if(!a)break;
   if(buildDroid(f,"Camp "+a[3],a[1],a[2],0,0,a[3])){
    if(at>=0)queue.splice(at,1);
    made[a[3]]=(made[a[3]]||0)+1;
   }
  }
 }
 if(sec>490&&enumDroid(me).length>=140&&sec%5<1){
  const old=enumDroid(me).filter(d=>d.order!==DORDER_RECYCLE&&d.weapons.length&&(/^(Cannon1Mk1|CyborgFlamer01)$/.test(d.weapons[0].id)||sec>800&&d.weapons[0].id==="Cannon2A-TMk1"||sec>1420&&/Cannon4AUTO|CyborgCannon/.test(d.weapons[0].id)||sec>2350&&d.weapons[0].id==="Laser4-PlasmaCannon"));
  if(old.length)orderDroid(old[0],DORDER_RECYCLE);
 }
 const free=enumDroid(me,DROID_CONSTRUCT).filter(d=>![DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR].includes(d.order));
 if(!free.length)return;
 for(let i=0;i<sites.length&&free.length;i++){
  let [t,k,x,y]=sites[i];
  if(t>sec+26)break;
  if(sec>t+180&&k!=="A0VTolFactory1"&&k!=="A0VtolPad")continue;
  if(pending[i]===-1||pending[i]>sec||!isStructureAvailable(k,me))continue;
  const even=k==="A0Sat-linkCentre"||k==="A0LasSatCommand";
  if(!south){x=mapWidth-1-x+Number(even);y=mapHeight-1-y+Number(even)}
  // If the frontal row is no longer reachable, reinforce the near side.
  if(k==="PillBox5"&&sec>t+22&&free.every(d=>!droidCanReach(d,x,y)))y=Y(86);
  const o=getObject(x,y);
  if(o&&o.type===STRUCTURE&&(o.status===BUILT||o.player!==me)){pending[i]=-1;continue}
  const d=near(free,{x,y});
  pending[i]=sec+5;
  if(o&&o.type===STRUCTURE?orderDroidObj(d,DORDER_HELPBUILD,o):orderDroidBuild(d,DORDER_BUILD,k,x,y))free.splice(free.indexOf(d),1);
 }
 for(const f of complete(VTOL_FACTORY)){
  if(!free.length)break;
  if(f.modules<2)orderDroidBuild(free.pop(),DORDER_BUILD,"A0FacMod1",f.x,f.y);
 }
}
function camp(){
 const all=enumDroid(me), enemies=enumRange(18,75,170,ENEMIES,true).filter(e=>!e.isVTOL);
 const hurt=all.filter(d=>d.health<90&&!d.isVTOL);
 const planes=all.filter(d=>d.isVTOL);
 const line=gameTime<1260000?91:gameTime<1710000?93:104;
 for(const d of all){
  if(d.order===DORDER_RECYCLE||d.droidType===DROID_CONSTRUCT)continue;
  if(d.isVTOL){
   if(d.order===DORDER_REARM||d.order===DORDER_ATTACK)continue;
   const target=near(enemies,startPositions[1-me]);
   if(target)orderDroidObj(d,DORDER_ATTACK,target);
   else if(planes.length>=8)orderDroidLoc(d,DORDER_SCOUT,18,Y(17));
   continue;
  }
  if(d.health>hp[d.id]){
   healed++;
   if(all.some(r=>r.droidType===DROID_REPAIR&&dist(r,d)<4))debug("NEAR_MECH "+[gameTime,d.id,hp[d.id],d.health]);
  }
  hp[d.id]=d.health;
  const m=d.droidType===DROID_REPAIR;
  const e=m?near(hurt,d):near(enemies,d);
  if(m&&e){
   if(dist(e,d)>3&&d.order!==DORDER_MOVE)orderDroidLoc(d,DORDER_MOVE,e.x,e.y);
   continue;
  }
  if(e&&d.weapons.length&&d.canHitGround&&(dist(d,e)<10||Y(e.y)>line-3)){
   if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,e);
   continue;
  }
  let p={x:7+d.id%23,y:Y(line+d.id%5+(m||d.health<45?5:0))};
  if(dist(d,p)>4&&d.order!==DORDER_MOVE)orderDroidLoc(d,DORDER_MOVE,p.x,p.y);
 }
}
function eventDroidBuilt(d){
 if(d.player===me&&d.droidType===DROID_REPAIR)debug("MECHANIC "+gameTime+" "+d.id)
}
function eventStructureBuilt(s){
 if(s.player===me&&s.stattype===DEFENSE)debug("DEFENCE "+gameTime+" "+s.name+" "+s.x+" "+s.y)
}
function evidence(){debug("BLACK "+gameTime+" "+[complete("PillBox1").length,complete("PillBox4").length,complete("PillBox5").length,complete("WallTower-DoubleAAGun").length,complete("P0-AASite-Laser").length,healed,complete("Emplacement-Howitzer105").length,complete("Emplacement-Howitzer-Incendiary").length,complete("Emplacement-PlasmaCannon").length,enumDroid(me,DROID_CONSTRUCT).length]+" "+JSON.stringify(made))}
setTimer("factory",1000);setTimer("camp",1500);setTimer("evidence",60000);
