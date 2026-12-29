// The first attack uses our own readiness. Enemy contact is a local threat,
// never an estimate of the size of the unseen army.
let offensive=null,rally=null,recovery=null,nextDecision=0,stallSince=0,waveNumber=0;
const researched=k=>getResearch(k,me).done;
const stamina=group=>group.reduce((n,d)=>n+Math.max(0,d.health)/100,0);
const sideOfWall=d=>(d.y-wallY)*Math.sign(uy);
function t4Ready(a){
 if(a.breached||a.gate>.86*a.fresh)return '';
 const advanced=a.assault+a.superBorg+a.rail;
 const support=a.upgraded+a.superBorg;
 if(a.retry){
  // Count healthy fighters in the base, excluding the repair queue and stragglers.
  const target=clamp(Math.ceil(.55*a.previous),48,68);
  const reserve=Math.max(target,Math.ceil(1.65*a.recentGate));
  if(a.home<reserve||a.home*5<4*a.fresh||a.returning||a.gate*2>=a.home)return '';
  if(a.loader&&a.damage&&support>=a.fresh*.55&&advanced>=a.fresh*.3)return 'reformed';
  if(a.atCapacity&&a.stalled&&a.home>=94&&a.upgraded>=28)return 'saturated';
  return '';
 }
 const quality=a.damage&&a.loader&&(a.assault>=12||a.superBorg>=10||a.rail>=3);
 if(a.fresh>=94&&a.upgraded>=34&&quality)return 'formed';
 if(a.loader&&a.fresh>=100&&a.upgraded>=a.fresh*.32&&advanced>=6&&a.gate*2<a.fresh)return 'ready';
 if(a.twin&&a.fresh>=80&&support>=50&&a.loader)return 'veteran';
 if(a.atCapacity&&a.fresh>=96&&a.upgraded>=28&&a.stalled)return 'saturated';
 return '';
}
function t4Fail(peak,hp,contacts,engaged,deep,falling,breach){
 if(breach>=10)return true;
 // Fall back while enough force remains to cover a withdrawal. A single
 // brief sighting or an uncontested advance cannot start a retreat.
 if(!engaged||!deep||hp>=Math.min(66,peak*.62))return false;
 return (falling&&contacts>=.68*hp)||(hp<peak*.43&&contacts>=.55*hp);
}
function recoveryOrders(army,units){
 const sign=Math.sign(uy);
 for(const d of army){
  const side=sideOfWall(d), target=nearest(units,d);
  const reach=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  if(side<=0&&target&&distance(d,target)<=reach-.3){
   g2order(orderDroidObj,d,DORDER_ATTACK,target);continue;
  }
  const lane=(d.x<18?7:29)+(d.id%3)-1;
  // Move all the way through the gate. Stagger the ranks and leave lanes clear.
  const slot=Math.floor(d.id/2)%23;
  const x=slot<2?4+slot:slot<21?7+slot:10+slot;
  const p=side>0?{x:lane,y:wallY-3*sign}:
      {x,y:wallY-sign*(2+Math.floor(d.id/42)%5)};
  if(distance(d,p)<1.6&&(d.order===DORDER_ATTACK||d.order===DORDER_MOVE)){
   g2order(orderDroid,d,DORDER_STOP);
  }else move(d,p);
 }
}
function t4Column(army,enemies,inside){
 const units=enemies.filter(e=>e.type===DROID);
 const fresh=army.filter(d=>d.health>65);
 const active=fresh.filter(d=>d.droidType===DROID_WEAPON&&!medium.slice(1).includes(d.weapons[0].id));
 const breach=units.filter(e=>sideOfWall(e)<-3).length;
 const gate=units.filter(e=>sideOfWall(e)<14).length;
 const hp=stamina(army),foe=stamina(units);
 const front=army.filter(d=>depth(d)>span*.40).length;
 const made=fresh.filter(d=>sideOfWall(d)<=0).length;
 if(offensive){
  const a=offensive;
  a.peak=Math.max(a.peak,hp);
  if(front>=army.length*.30&&units.length)a.engaged=true;
  const local=units.filter(d=>depth(d)>span*.32);
  if(!a.sample||gameTime-a.sample>=4000){
   a.history.push([gameTime,hp]);a.sample=gameTime;
   if(a.history.length>6)a.history.shift();
   g2emit("PUSH",[gameTime,waveNumber,hp,a.peak,local.length,front,breach,made]);
  }
  const earlier=a.history[0];
  const falling=hp<earlier[1]-Math.max(3,a.peak*.045);
  const emergency=front>12?breach:0;
  if(t4Fail(a.peak,hp,local.length,a.engaged,local.length>=12,falling,emergency)){
   if(!a.weak)a.weak=gameTime;
  }else a.weak=0;
  if(a.weak&&gameTime-a.weak>=5000){
   const retreat=army.filter(d=>sideOfWall(d)>0).map(d=>[d.id,d.x,d.y,d.health]);
   g2emit("REGROUP",[gameTime,waveNumber,hp,foe,front,breach]);
   g2emit("WITHDRAW",[gameTime,waveNumber,retreat,a.peak,local.length]);
   recovery={peak:a.peak,ids:new Set(retreat.map(d=>d[0])),seen:new Set(),gate:[],sample:0};
   rally={start:gameTime,last:gameTime,best:0};
   offensive=null;released=false;mustering=true;search=false;stallSince=0;
   sortie=[];scouts=[];motionState=null;motionEpoch=0;motionSeen={};
  }
 }
 if(recovery){
  const r=recovery;
  // Track original fighters, including those in transit to a repair centre.
  // Disappearance never earns a successful return.
  const live=enumDroid(me).filter(d=>r.ids.has(d.id));
  const crossed=live.filter(d=>sideOfWall(d)<=0&&!r.seen.has(d.id));
  for(const d of crossed)r.seen.add(d.id);
  if(crossed.length)g2emit("RETURNED",[gameTime,waveNumber,crossed.map(d=>[d.id,d.x,d.y,d.health])]);
  r.gate.push([gameTime,gate]);
  while(r.gate[0][0]<gameTime-12000)r.gate.shift();
  const away=live.filter(d=>sideOfWall(d)>0).length;
  if(gameTime-r.sample>=5000){
   g2emit("RESERVE",[gameTime,waveNumber,made,fresh.length,away,r.seen.size,live.length,gate]);
   r.sample=gameTime;
  }
  if(rally){
   if(r.seen.size>rally.best){rally.last=gameTime;rally.best=r.seen.size;}
   const accounted=away<=Math.floor(live.length*.15);
   const stalled=gameTime-rally.last>30000;
   if((accounted||stalled)&&gameTime-rally.start>=11000){
    g2emit("RALLIED",[gameTime,waveNumber,hp,made,r.seen.size,away,accounted?"accounted":"stalled"]);
    rally=null;mustering=false;
   }
  }
 }
 if(!released&&!rally&&chosen&&crew.released){
  const atCapacity=countDroid(DROID_ANY,me)>=getDroidLimit(me)-5;
  if(!atCapacity)stallSince=0;
  else if(!stallSince)stallSince=gameTime;
  const a={health:hp,enemyHealth:foe,gate,breached:inside,fresh:fresh.length,upgraded:active.length,
   rail:active.filter(d=>anti.includes(d.weapons[0].id)).length,
   assault:active.filter(d=>burst.includes(d.weapons[0].id)).length,
   superBorg:fresh.filter(d=>d.body==="CyborgHeavyBody").length,
   loader:researched("R-Wpn-Cannon-ROF02"),damage:researched("R-Wpn-Cannon-Damage06"),
   twin:researched("R-Wpn-Cannon6TwinAslt"),retry:!!recovery,home:made,atCapacity,
   previous:recovery?recovery.peak:0,recentGate:recovery?Math.max(...recovery.gate.map(p=>p[1])):gate,
   returning:!!rally,stalled:!!stallSince&&gameTime-stallSince>90000};
  const reason=t4Ready(a);
  if(reason||gameTime>=nextDecision){
   g2emit("ASSESS",[gameTime,reason,a]);nextDecision=gameTime+10000;
  }
  if(reason){
   released=true;mustering=false;waveNumber++;stallSince=0;recovery=null;
   offensive={peak:hp,history:[],weak:0,engaged:false};
   debug("COUNTER "+gameTime+" "+fresh.length+" "+active.length+" "+gate+" "+reason);
  }
 }
 if(recovery){
  recoveryOrders(army,units);
  return true;
 }
 return false;
}