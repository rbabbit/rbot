// Strategic observation is sampled at the same 1.5 s cadence as the training logs.
// Only local contacts are counted. A lost contact is never counted as a kill.
const plan={mode:"build",contact:new Map(),history:[],next:0,age:0,
 risk:0,forecast:0,screen:.31,antiTank:0,indirect:0,infantry:0,adapted:false,
 peak:0,pressure:0,capital:0,
 rearm:false,proposal:"balanced", lanes:[0,0], visible:0, tendency:0};
const sideOfWall=d=>(d.y-wallY)*Math.sign(uy);
const stamina=a=>a.reduce((s,d)=>s+d.health*.01,0);
const researched=k=>getResearch(k,me).done;
function predictStrength(x){
 const m=forecastNet;
 const u=x.map((k,i)=>clamp((k-m.mu[i])/m.sd[i],-3,3));
 return m.w.reduce((z,row,i)=>z+m.v[i]*Math.tanh(row.reduce((s,k,j)=>s+k*u[j],m.b[i])),m.c);
}
function observe(){
 if(gameTime<plan.next)return;
 plan.next=gameTime+1500;
 const army=enumDroid(me).filter(guns);
 const seen=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
   .filter(d=>d.type===DROID);
 const ground=seen.filter(d=>guns(d)&&!d.isVTOL);
 const bases=enumStruct(me).filter(s=>s.status===BUILT);
 const level=t=>bases.filter(s=>s.stattype===t).length;
 const avg=(a,fn)=>a.length?a.reduce((s,x)=>s+fn(x),0)/a.length:0;
 const cx=avg(army,d=>d.x),cy=avg(army,d=>d.y), hp=stamina(army);
 const st={hp,n:seen.length};
 plan.history.push(st);if(plan.history.length>11)plan.history.shift();
 const then=plan.history[0];
 const input=[army.length/150,army.filter(d=>d.droidType===DROID_CYBORG).length/150,
    hp/Math.max(1,army.length),avg(army,d=>Number(d.order===DORDER_MOVE||d.order===DORDER_SCOUT)),
    avg(army,d=>Math.hypot(d.x-cx,d.y-cy))/50,Math.abs(cy-home.y)/150,seen.length/100,
    seen.length?Math.abs(cy-avg(seen,d=>d.y))/150:1,
    clamp(Math.min(3,playerPower(me)/3000)-queuedPower(me)/3000,0,1),
    Math.min(level(FACTORY),level(CYBORG_FACTORY))/5,(hp-then.hp)/30,(seen.length-then.n)/100];
 const pred=predictStrength(input);
 plan.forecast=plan.history.length===11&&army.length>=12?clamp(pred,-hp,Math.max(0,getDroidLimit(me)-hp)):0;
 plan.risk=clamp(-plan.forecast/Math.max(12,hp),0,1);
 plan.tendency=hp-then.hp;
 plan.capital=spare();plan.visible=ground.length;
 plan.pressure=ground.filter(d=>sideOfWall(d)<14).length;
 plan.lanes=[ground.filter(d=>d.x<mapWidth/2).length,ground.filter(d=>d.x>=mapWidth/2).length];
 for(const d of ground){
  const w=d.weapons[0].id;
  plan.contact.set(d.id,{time:gameTime,kind:weaponRoles[w],legs:d.droidType===DROID_CYBORG});
 }
 let total=0,at=0,ind=0,inf=0;
 for(const [id,d] of plan.contact){
  const age=gameTime-d.time;
  if(age>45000){plan.contact.delete(id);continue;}
  const weight=1-age/45000;
  total+=weight;at+=weight*Number(d.kind==="ANTI TANK");
  ind+=weight*Number(d.kind==="ARTILLERY ROUND");inf+=weight*Number(d.legs);
 }
 plan.recent=total;
 if(total>=4){
  plan.antiTank=at/total;plan.indirect=ind/total;plan.infantry=inf/total;
  plan.adapted=true;
 }
 // The screen counters anti-tank fire. Artillery reverses that incentive.
 const screenValue=modifiers.atTank-modifiers.atLeg;
 const splashValue=modifiers.splashLeg-modifiers.splashTank;
 plan.screen=clamp(.31+plan.antiTank*screenValue*.49-plan.indirect*splashValue*.68, .19,.59);
 plan.proposal=plan.risk>.14||plan.rearm?"replace":plan.antiTank>plan.indirect+.13?"screen":
                 plan.infantry>.34||plan.indirect>.21?"splash":"balanced";
 // Keep both flanks mobile. Withhold a wing from deep patrol while rebuilding.
 posture=2;caution=plan.rearm?2:1;chosen=chosen||plan.adapted;
 g2emit("PLAN",[gameTime,input,pred,plan.mode,plan.proposal,plan.screen,plan.capital,plan.pressure,
    plan.antiTank,plan.indirect,plan.infantry,hp,plan.forecast]);
}
// A single dispatcher ranks strategic goals and expands only legal dependencies.
// Two labs cannot claim the same topic. Native availability remains authoritative.
function prioritiesFor(s,done){
 const orders=[],scores=new Map();
 function want(topic,score){
  if(done(topic))return;
  const prev=scores.get(topic);
  if(prev===undefined)orders.push(topic);
  if(prev===undefined||prev<score)scores.set(topic,score);
 }
 const needs=s.capital<600||s.rearm;
 const power=done("R-Struc-Research-Upgrade04");
 const cycling=done("R-Wpn-Cannon5");
 const armoured=s.proposal==="screen";
 const core=["R-Struc-RepairFacility","R-Vehicle-Body05","R-Struc-Research-Upgrade02","R-Struc-Factory-Upgrade01","R-Wpn-Cannon-Damage02"];
 core.forEach((k,i)=>want(k,210-i));
 want("R-Struc-Research-Upgrade03",201);
 want("R-Wpn-Cannon-Damage04",198);
 want("R-Wpn-Cannon-Accuracy01",197);
 want("R-Cyborg-Metals03",191);
 want("R-Vehicle-Metals02",190);
 want("R-Wpn-Cannon4AMk1",196);
 want("R-Struc-Research-Upgrade04",195);
 if(power){
  want("R-Struc-Power-Upgrade01",needs?205:195);
  if(done("R-Struc-Power-Upgrade01")){
   want("R-Struc-Power-Upgrade01b",needs?186:143);
   if(done("R-Struc-Power-Upgrade01b"))want("R-Struc-Power-Upgrade01c",needs?177:137);
  }
 }
 if(campSeen||airCount)want("R-Wpn-AAGun01",204);
 want("R-Wpn-Cannon-ROF01",192);
 want("R-Wpn-Cannon5",192);
 want("R-Struc-Research-Upgrade06",189);
 want("R-Wpn-Cannon-Damage06",188);
 want("R-Struc-Factory-Upgrade04",187);
 want("R-Cyborg-Metals04",armoured?186:177);
 want("R-Wpn-Cannon2Mk1",176);
 want("R-Cyborg-Hvywpn-Mcannon",175);
 if(cycling){
  want("R-Wpn-Cannon-ROF02",197);
  want("R-Wpn-Cannon6TwinAslt",194);
  want("R-Cyborg-Hvywpn-Acannon",armoured?193:182);
 }
 want("R-Wpn-Cannon-Accuracy02",181);
 want("R-Vehicle-Metals03",s.infantry>.45?187:174);
 want("R-Cyborg-Hvywpn-HPV",172);
 want("R-Wpn-Cannon-Damage07",171);
 want("R-Struc-Research-Upgrade07",170);
 want("R-Wpn-RailGun01",169);
 want("R-Struc-Factory-Upgrade07",s.rearm?167:120);
 want("R-Vehicle-Metals04",161);
 want("R-Cyborg-Metals05",armoured?159:117);
 const follow=[...rail,...foundry,...refine,...doctrine[g2High],...advance,
    ...researchPlan,...cannonSupport,...Object.keys(cannonTree)];
 follow.forEach((k,i)=>want(k,100-i/100));
 return orders.sort((a,b)=>scores.get(b)-scores.get(a));
}
function researchBudget(labs,funds){
 const idle=labs.filter(structureIdle);
 if(!idle.length||funds<=0)return funds;
 const cache=new Map();
 function done(k){
  if(!cache.has(k))cache.set(k,researched(k));
  return cache.get(k);
 }
 const queue=prioritiesFor(plan,done);
 const booked=new Set();
 function next(k){
  if(done(k)||booked.has(k)||getResearch(k,me).started)return null;
  const deps=parents[k]||[];
  let waiting=false;
  for(const q of deps){
   if(done(q))continue;
   waiting=true;
   const topic=next(q);
   if(topic)return topic;
  }
  return waiting?null:k;
 }
 for(const lab of idle){
  if(funds<=0)break;
  for(const goal of queue){
   const k=next(goal);
   if(!k)continue;
   booked.add(k);
   const cost=prices[k]||0;
   // Queue a critical prerequisite even during a short power shortage.
   if(g2study(lab,k)){
    g2emit("LAB",[gameTime,lab.id,k,funds,goal,cost]);funds-=cost;break;
   }
  }
 }
 return funds;
}

// Use a common unit budget for both types of factories. Reserve slots for
// whichever class is underrepresented and account for accepted queues this tick.
function weapons(specialist=false){
 const armour=plan.antiTank>plan.infantry&&plan.indirect<.15;
 const primary=(plan.adapted?armour&&plan.proposal!=="replace":g2High!==2)?
     (plan.adapted?[burst[0],medium[0],burst[1]]:[medium[0],...burst]):[...burst,medium[0]];
 const support=specialist&&g2High===1&&plan.proposal!=="replace";
 return [...(support?siege:[]),...anti,...primary,...siege,...medium.slice(1)];
}
function produce(){
 let funds=researchBudget(built(RESEARCH_LAB).sort((a,b)=>a.id-b.id),spare());
 if(!crew.released)return;
 const all=enumDroid(me),combat=all.filter(guns);
 const plants=built(FACTORY),cybers=built(CYBORG_FACTORY);
 const idle=plants.filter(f=>structureIdle(f)&&!crew.queued.has(f.id));
 const infantry=cybers.filter(structureIdle);
 let borg=combat.filter(d=>d.droidType===DROID_CYBORG).length;
 let tanks=combat.filter(d=>d.droidType===DROID_WEAPON).length;
 let aa=combat.filter(isFlak).length;
 const quota=airRisk()?Math.min(24,(campSeen?10:5)+airCount):0;
 const need=clamp(plan.screen||.31,.18,.60);
 const screenGoal=Math.ceil(need*Math.max(24,combat.length+idle.length+infantry.length));
 let rescue=!built(repairBay).length&&!enumDroid(me,DROID_REPAIR).length&&combat.filter(d=>d.health<55).length>1;
 let scan=attackedByArtillery>0&&!enumDroid(me,DROID_SENSOR).length;
 function queueBorg(f){
  const options=plan.infantry>.35?[...superBorg.slice(0,2),superBorg[3],superBorg[2],...superBorg.slice(4)]:superBorg;
  let w=options.find(available);
  if(!w)return;
  if(plan.adapted&&plan.infantry>.50&&!w.includes("Hvywpn")&&!w.includes("Rail")&&
      available("CyborgChaingun")&&borg%3===0)w="CyborgChaingun";
  const body=w.includes("Hvywpn")?"CyborgHeavyBody":"CyborgLightBody";
  if(g2make(f,w,body,"CyborgLegs",0,0,w)){funds-=costOf(w,body,"CyborgLegs");borg++;}
 }
 function costOf(w,body,prop){
  return (prices[w]||75)+Math.floor((prices[body]||40)*(1+(prices[prop]||0)/100));
 }
 function queueTank(f){
  if(rescue&&available("LightRepair1")&&g2make(f,"Repair",templateBody.VLIGHT,templateProp.LIGHT,0,0,["HeavyRepair","LightRepair1"])){
   rescue=false;funds-=120;return;
  }
  if(scan&&available("SensorTurret1Mk1")&&g2make(f,"Sensor",templateBody.LIGHT,templateProp.LIGHT,0,0,"SensorTurret1Mk1")){
   scan=false;funds-=120;return;
  }
  const body=available("Body5REC")&&f.modules>=1?"Body5REC":"Body1REC";
  const drive=available("HalfTrack")?"HalfTrack":"wheeled01";
  if(aa<quota&&available(flak)&&g2make(f,flak,body,drive,0,0,flak)){aa++;funds-=220;return;}
  const specialist=f.id===plants[0].id&&tanks>30;
  const gun=weapons(specialist).find(available);
  if(!gun)return;
  const heavy=f.modules>=2&&(siege.includes(gun)||anti.includes(gun)||attackedByArtillery>50);
  const chassis=heavy?(["Body14SUP","Body13SUP","Body12SUP","Body10MBT","Body9REC"].find(available)||body):body;
  const prop=heavy&&specialist&&available("tracked01")?"tracked01":drive;
  if(g2make(f,gun,chassis,prop,0,0,gun)){
   funds-=costOf(gun,chassis,prop);tanks++;
   g2emit("DESIGN",[gameTime,g2High,f.id,gun,chassis,prop,specialist]);
  }
 }
 // Never leave the whole factory row waiting for a locked or destroyed class.
 while(funds>0&&(idle.length||infantry.length)){
  if(infantry.length&&(borg<need*(tanks+borg)||!idle.length)){
   if(borg>=screenGoal&&plants.length)break;
   queueBorg(infantry.shift());
  }else queueTank(idle.shift());
 }
 if(funds>600&&built(REARM_PAD).length)for(const f of built(VTOL_FACTORY).filter(structureIdle))monoFactory3(f);
}