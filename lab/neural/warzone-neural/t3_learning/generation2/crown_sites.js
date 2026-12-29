
// One terrain plan shared by defence, task assignment and assault pathing.
const crownSites=["WallTower-Rail3","Emplacement-Rail3","WallTower-Rail2","Emplacement-Rail2",
 "GuardTower-Rail1","Emplacement-PlasmaCannon","PillBox-Cannon6","WallTower-HPVcannon",
 "Emplacement-HPVcannon","Wall-VulcanCan","WallTower04","WallTower03","WallTower02","PillBox4"];
let fcOrder=null,nextSite=0;
function crewPlan(trucks){
 if(crew.line.length||!trucks.length)return;
 const y=columnRox.wallY,doors=columnRox.doors;
 const line=[];
 for(let x=4;x<=32;x++){
  const key=doors.includes(x)?engGate:(x%3===0||x===4||x===32)?engGun:engWall;
  const p={x,y,key};
  if(!isStructureAvailable(key,me))return;
  if(!engLand(p)||!structureCanFit(key,x,y)||!trucks.some(d=>droidCanReach(d,x,y))){
   crew.planFailures++;
   if(crew.planFailures===1)g2emit("BLOCKED",[gameTime,p]);
   if(crew.planFailures>=4){crewFallbackPlan(trucks);return;}
   return;
  }
  line.push(p);
 }
 crew.line=line.sort((a,b)=>Math.abs(a.x-18)-Math.abs(b.x-18));
 crew.front=engDepth(line[0]);
 g2emit("LINE",[gameTime,crew.line]);
}
function crownSite(free,all,claimed){
 fcOrder=null;
 if(!crew.released||!free.length||gameTime<nextSite||playerPower(me)-queuedPower(me)<260)return;
 nextSite=gameTime+1600;
 const air=enumVtol(enemy).length;
 const aa=air>0&&countStruct("AASite-QuadBof",me)<Math.min(12,air+1);
 const types=aa?["AASite-QuadBof",...crownSites]:crownSites;
 const key=types.find(k=>isStructureAvailable(k,me)&&countStruct(k,me)<getStructureLimit(k,me));
 if(!key)return;
 const backline=all.filter(s=>engDepth(s)>5&&engDepth(s)<crew.front&&s.weapons&&s.weapons.length);
 if(backline.length>=24&&!aa)return;
 const occupied=new Set(all.map(engTile));
 const p=Array.from({length:36},(_,i)=>columnRox.hardpoint(i))
  .find(q=>engLand(q)&&!crewReserved(q)&&!occupied.has(engTile(q))&&!claimed.has(engTile(q))&&
    crew.safe(q)&&structureCanFit(key,q.x,q.y)&&free.some(d=>crew.pathClear(d,q)&&droidCanReach(d,q.x,q.y)));
 if(p)fcOrder={item:{key,cost:220},loc:p};
}
function eventDestroyed(o){if(o)columnRox.eventDestroyed(o);}
function g2tick(){
 dumbState();
 crewTick();
 columnRox.produce();
 columnRox.fight();
}
