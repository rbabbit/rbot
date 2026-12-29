// One owner for the army. A failed push leaves a record of the force it
// committed. The following plan must account for surviving units and losses.
let chosen=false,posture=2,caution=1,mustering=false,breached=false;
let returning={},fixed={},recovery=null,offensive=null,waveNumber=0,nextDecision=0;
const withdrawUntil={},regroupAt={};
const W=[];
function hardpoint(k){return {x:5+(k*7%12)*2,y:wallY-Math.sign(uy)*(3+3*Math.floor(k/12))};}
function eventDestroyed(o){if(o.type===DROID)motionDeath(o);}
function phase(name,cause){
 if(plan.mode===name)return;
 g2emit("PHASE",[gameTime,plan.mode,name,cause,plan.forecast,plan.visible,plan.tendency]);
 plan.mode=name;plan.age=gameTime;
}
function optionsFor(s,delta){
 // Utility is expressed in fighters. The forecast is a bounded reserve for
 // likely losses, never permission to count unfinished units as ready.
 const reserve=Math.max(0,-delta);
 const value=s.fresh+.22*s.upgraded+.21*s.superBorg+.12*s.assault+.25*s.rail-reserve;
 const hold=Math.max(.73*s.capacity+Math.min(18,s.gate*.24),s.recent*.91);
 const advantage=value-hold;
 const urgent=s.gate>=.45*s.fresh;
 const modern=s.upgraded+s.superBorg;
 const force=s.loader&&s.damage&&modern>=.32*s.fresh;
 const pressure=s.atCapacity&&s.loader&&s.assault+s.superBorg>=7;
 const ready=force||pressure||s.rail>=8;
 const restoring=s.retry&&(s.home<Math.min(s.capacity-6,.78*s.previous)||
                    s.rest<12000||modern<s.fresh*.49||s.returning);
 const breach=s.breached||s.gate>.90*s.fresh;
 const launch=!breach&&!restoring&&ready&&advantage>=0&&s.fresh>0;
 return [launch?(s.retry?"renew":urgent?"intercept":"strike"):"",advantage];
}
function fate(s,delta){
 if(s.breach>=10&&s.front>12)return "base";
 if(!s.engaged||s.local<10)return "go";
 const projected=s.hp+Math.min(0,delta);
 const pressed=(projected<s.local*.91||s.hp<s.local*.8);
 const losing=s.change<-.04*s.peak;
 if(pressed&&losing&&s.hp<s.peak*.58&&s.front>0)return "withdraw";
 if(pressed&&losing&&s.hp<s.peak*.8)return "support";
 return "go";
}
function command(army,enemies,inside){
 const units=enemies.filter(d=>d.type===DROID);
 const gate=units.filter(d=>sideOfWall(d)<14).length;
 const hp=stamina(army),fresh=army.filter(d=>d.health>65);
 const made=fresh.filter(d=>sideOfWall(d)<=0).length;
 const front=army.filter(d=>depth(d)>span*.4).length;
 const local=units.filter(d=>depth(d)>span*.32).length;
 const breach=units.filter(d=>sideOfWall(d)<-3).length;
 if(offensive){
  const a=offensive;
  a.peak=Math.max(a.peak,hp);plan.peak=Math.max(plan.peak,a.peak);
  if(front>=army.length*.30&&units.length)a.engaged=true;
  const p={peak:a.peak,hp,local,front,breach,change:plan.tendency,engaged:a.engaged};
  const action=fate(p,plan.forecast);
  if(!a.sample||gameTime-a.sample>=3000){
   g2emit("PUSH",[gameTime,waveNumber,hp,a.peak,local,front,breach,made]);
   g2emit("RISK",[gameTime,p,plan.forecast,action,fate(p,0)]);a.sample=gameTime;
  }
  if(action==="base"||action==="withdraw"){
   if(!a.weak)a.weak=gameTime;
  }else a.weak=0;
  if(a.weak&&gameTime-a.weak>=4500){
   const retreat=army.filter(d=>sideOfWall(d)>0).map(d=>[d.id,d.x,d.y,d.health]);
   g2emit("REGROUP",[gameTime,waveNumber,hp,stamina(units),front,breach]);
   g2emit("WITHDRAW",[gameTime,waveNumber,retreat,a.peak,local]);
   recovery={ids:new Set(retreat.map(d=>d[0])),seen:new Set(),last:gameTime,start:gameTime,sample:0,at:0};
   phase("reform",action);plan.rearm=true;released=false;search=false;offensive=null;
   scouts=[];motionState=null;motionEpoch=0;motionSeen={};mustering=true;
  }else{
   if(action==="support"||a.weak)phase("support","cover");
   else if(plan.mode==="support"&&gameTime-plan.age>6000)phase("strike","relief");
   return false;
  }
 }
 if(recovery){
  const r=recovery,live=enumDroid(me).filter(d=>r.ids.has(d.id));
  const crossed=live.filter(d=>sideOfWall(d)<=0&&!r.seen.has(d.id));
  if(crossed.length){
   for(const d of crossed)r.seen.add(d.id);
   r.last=gameTime;
   g2emit("RETURNED",[gameTime,waveNumber,crossed.map(d=>[d.id,d.x,d.y,d.health])]);
  }
  const away=live.filter(d=>sideOfWall(d)>0).length;
  if(gameTime-r.sample>=4500){
   g2emit("RESERVE",[gameTime,waveNumber,made,fresh.length,away,r.seen.size,live.length,gate]);r.sample=gameTime;
  }
  if(!r.at&&(away<=live.length*.15||gameTime-r.last>=30000)){
   r.at=gameTime;
   g2emit("RALLIED",[gameTime,waveNumber,hp,made,r.seen.size,away,away<=live.length*.15?"accounted":"stalled"]);
  }
 }
 if(!crew.released||!army.length)return false;
 const active=fresh.filter(d=>d.droidType===DROID_WEAPON&&!medium.slice(1).includes(d.weapons[0].id));
 const a={fresh:fresh.length,home:made,upgraded:active.length,gate,breached:inside,health:hp,
   assault:active.filter(d=>burst.includes(d.weapons[0].id)).length,
   rail:active.filter(d=>anti.includes(d.weapons[0].id)).length,
   superBorg:fresh.filter(d=>d.body==="CyborgHeavyBody").length,
   loader:researched("R-Wpn-Cannon-ROF02"),damage:researched("R-Wpn-Cannon-Damage06"),
   retry:!!recovery,previous:plan.peak,returning:!!recovery&&!recovery.at,
   rest:recovery&&recovery.at?gameTime-recovery.at:0,recent:plan.recent,
   capacity:Math.max(1,getDroidLimit(me)-crew.cap),atCapacity:countDroid(DROID_ANY,me)>=getDroidLimit(me)-5};
 const [reason,advantage]=optionsFor(a,plan.forecast);
 if(reason||gameTime>=nextDecision){
  g2emit("ASSESS",[gameTime,reason,a,advantage,plan.forecast,optionsFor(a,0)[0]]);
  nextDecision=gameTime+4500;
 }
 if(reason){
  released=true;waveNumber++;mustering=false;plan.rearm=false;recovery=null;
  phase("strike",reason);plan.peak=Math.max(plan.peak,hp);
  offensive={peak:hp,weak:0,engaged:false};
  debug("COUNTER "+gameTime+" "+a.fresh+" "+a.upgraded+" "+a.gate+" "+reason);
  return false;
 }
 if(recovery){recoveryOrders(army,units);return true;}
 phase(inside||gate?"defend":"muster",inside?"breach":gate?"gate":"assemble");
 return false;
}
// Refit only at capacity, away from the firing line and at available plant throughput.
function refit(line,all,enemies){
 if(released||gameTime<nextRotate||!available(medium[0])||spare()<400||
     plan.pressure>armyLimit()/4||all.length<getDroidLimit(me)-4)return false;
 const pending=all.filter(d=>d.order===DORDER_RECYCLE).length;
 const room=built(FACTORY).filter(structureIdle).length-pending;
 if(room<=0)return false;
 const old=line.filter(d=>medium.slice(1).includes(d.weapons[0].id)&&sideOfWall(d)<0&&
    !enemies.some(e=>distance(e,d)<12)).sort((a,b)=>a.health-b.health);
 for(const d of old.slice(0,room))g2order(orderDroid,d,DORDER_RECYCLE);
 if(old.length)nextRotate=gameTime+9000;
 return !!old.length;
}
function armyLimit(){return getDroidLimit(me)-crew.cap;}