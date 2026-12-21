// Reconstruct player 1's build sites and tech sequence in both orientations.
const south=startPositions[me].y>mapHeight/2;
const Y=y=>south?y:mapHeight-1-y;
const gap=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const finished=k=>enumStruct(me,k).filter(s=>s.status===BUILT);
const armed=d=>d.weapons&&d.weapons.length;
let mg=0,retreats=0,cycleAt=0,withdraw=0,lastPrint=0;
function industry(){
 let cash=playerPower(me)-queuedPower(me);
 for(const lab of finished(RESEARCH_LAB).filter(structureIdle)){
  if(cash<65)break;
  for(const tech of bp.research){
   if(!getResearch(tech,me).done&&pursueResearch(lab,tech)){cash-=85;break;}
  }
 }
 const us=enumDroid(me),sec=gameTime/1000;
 let workers=us.filter(d=>d.droidType===DROID_CONSTRUCT).length;
 let borg=us.filter(d=>d.droidType===DROID_CYBORG).length;
 const rail=componentAvailable("RailGun1Mk1"),twin=componentAvailable("Cannon6TwinAslt");
 const w=rail?"RailGun1Mk1":twin?"Cannon6TwinAslt":"Cannon4AUTOMk1";
 for(const f of finished(FACTORY))if(!structureIdle(f)){const q=getDroidProduction(f);if(q&&q.droidType===DROID_CONSTRUCT)workers++;}
 for(const f of finished(FACTORY).filter(structureIdle)){
  if(cash<85||!componentAvailable("HalfTrack"))break;
  if(workers<15){if(buildDroid(f,"Truck","Body1REC","HalfTrack",0,0,"Spade1Mk1")){workers++;cash-=85;}continue;}
  if(mg<45&&componentAvailable("MG3Mk1")&&componentAvailable("Body5REC")){
   if(buildDroid(f,"HMG","Body5REC","HalfTrack",0,0,"MG3Mk1")){mg++;cash-=155;}
  }else if(componentAvailable(w)&&componentAvailable("Body11ABT")&&buildDroid(f,"Python "+w,"Body11ABT","HalfTrack",0,0,w))cash-=285;
 }
 const needle=componentAvailable("Cyb-Wpn-Rail1");
 for(const f of finished(CYBORG_FACTORY).filter(structureIdle)){
  if(cash<70||borg>=(needle?48:twin?66:90))break;
  if(buildDroid(f,"Infantry","CyborgLightBody","CyborgLegs",0,0,needle?"Cyb-Wpn-Rail1":"CyborgCannon")){borg++;cash-=95;}
 }
 const idle=us.filter(d=>d.droidType===DROID_CONSTRUCT&&![DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR].includes(d.order));
 for(const [at,xx,y,key] of bp.build){
  const x=key==="A0RepairCentre3"?18+(xx-20)*3:xx;
  if(!idle.length||cash<80)break;
  if(sec<at-15||!isStructureAvailable(key,me))continue;
  const obj=getObject(x,Y(y));
  if(obj&&obj.type===STRUCTURE){
   if(obj.status!==BUILT&&orderDroidObj(idle[0],DORDER_HELPBUILD,obj))idle.shift();
   continue;
  }
  if(orderDroidBuild(idle[0],DORDER_BUILD,key,x,Y(y))){idle.shift();cash-=95;}
 }
}
function field(){
 const own=enumDroid(me).filter(d=>armed(d)&&d.order!==DORDER_RECYCLE);
 const seen=enumRange(18,Math.floor(mapHeight/2),mapHeight,ENEMIES,true);
 const contacts=seen.filter(e=>e.type===DROID&&armed(e));
 const sec=gameTime/1000;
 const danger=contacts.some(e=>Y(e.y)>107);
 const bays=finished("A0RepairCentre3").length;
 const injured=own.filter(d=>d.health<70).length;
 if(!danger&&sec>180&&sec>=withdraw+45&&injured>own.length*.48)withdraw=sec+38;

 const [lane,rank]=bp.route[Math.min(bp.route.length-1,Math.floor(sec/5)+1)];
 const behind=sec>=1930?6:rank;
 const front=contacts.reduce((a,e)=>Math.max(a,Y(e.y)),0);
 const hold=danger?front:withdraw>sec?104:behind;
 const upgrade=own.filter(d=>(sec>=765&&d.weapons[0].id==="MG3Mk1")||(sec>=1000&&componentAvailable("Cannon6TwinAslt")&&d.weapons[0].id==="Cannon4AUTOMk1")||(sec>=1490&&componentAvailable("Cyb-Wpn-Rail1")&&d.weapons[0].id==="CyborgCannon"));
 if(sec>=cycleAt&&!danger&&own.length>=85&&upgrade.length){
  for(const d of upgrade.slice(0,5))orderDroid(d,DORDER_RECYCLE);
  cycleAt=sec+11;
 }
 if(sec>=lastPrint+60){debug("MURAD "+[sec,own.length,mg,bays,retreats,Math.round(own.reduce((n,d)=>n+Y(d.y),0)/Math.max(1,own.length)),injured,upgrade.length,own.filter(d=>d.body==="Body11ABT").length,enumDroid(me).length,playerPower(me),enumStruct(me).length].join(" "));lastPrint=sec;}
 for(const d of own){
  if(d.order===DORDER_RECYCLE)continue;
  if(!bays&&d.health<77){if(d.order!==DORDER_RTB)orderDroid(d,DORDER_RTB);continue;}
  if(bays&&d.order===DORDER_RTR&&d.health<98)continue;
  if(bays&&d.health<(danger?36:withdraw>sec||sec>=770&&sec<865?95:76)&&orderDroid(d,DORDER_RTR)){retreats++;continue;}
  let best=null,score=1e5;
  if(danger||sec>=1930)for(const e of seen){
   const r=(d.x-e.x)**2+(d.y-e.y)**2;
   if(r>81)continue;
   const cost=r+e.health*.18+(e.type===STRUCTURE?28:0);
   if(cost<score){score=cost;best=e;}
  }
  const x=Math.max(4,Math.min(32,lane+d.id%5-2));
  const y=Y(Math.min(129,hold+(d.droidType===DROID_CYBORG?0:3)+d.id%4));
  if(best&&(danger||sec>=1930)){orderDroidObj(d,DORDER_ATTACK,best);continue;}
  if(Math.abs(y-d.y)>1||Math.abs(x-d.x)>1)orderDroidLoc(d,DORDER_MOVE,x,y);
 }
}
setTimer("industry",1000);setTimer("field",750);




