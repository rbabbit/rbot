
// T4. Use actual research and the force currently able to fight.
// Every launch path for the rocket matchup comes through this decision.
let offensive=null, rally=null, nextDecision=0, stallSince=0, waveNumber=0;
const researched=k=>getResearch(k,me).done;
const stamina=group=>group.reduce((n,d)=>n+Math.max(0,d.health)/100,0);
function t4Ready(a) {
 const quality=a.damage&&a.loader&&(a.assault>=12||a.superBorg>=10||a.rail>=3);
 const formed=a.fresh>=94&&a.upgraded>=34&&a.fresh>1.15*a.gate;
 // A small group in view says nothing about the reserve behind it.
 // A second push needs a reassembled force on our side of the gates.
 const restored=a.retry&&quality&&a.home>=50&&a.fresh>=60&&
    a.upgraded+a.superBorg>=36&&a.gate*2<a.fresh;
 const late=a.twin&&a.fresh>=80&&a.upgraded+a.superBorg>=50&&a.loader;
 // A damaged lab or factory must not leave a full, healthy army pinned forever.
 const capped=a.atCapacity&&a.fresh>=96&&a.upgraded>=28&&a.stalled;
 if(a.breached||a.gate>.86*a.fresh)return '';
 if(formed&&quality)return 'formed';
 if(restored)return 'reformed';
 if(late)return 'veteran';
 if(capped)return 'saturated';
 return '';
}
function t4Fail(peak,hp,foe,engaged,deep,falling,breach){
 // No estimates of kills from vanished IDs. Require a sustained loss of
 // combat strength as well as actual enemy contact and numerical pressure.
 return (engaged&&deep&&falling&&hp<.58*peak&&foe>1.20*hp)||breach>=10;
}
function t4Column(army,enemies,inside){
 const units=enemies.filter(e=>e.type===DROID);
 const fresh=army.filter(d=>d.health>65);
 const active=fresh.filter(d=>d.droidType===DROID_WEAPON&&!medium.slice(1).includes(d.weapons[0].id));
 const breach=units.filter(e=>depth(e)<depth({x:18,y:wallY})-3).length;
 const gate=units.filter(e=>(e.y-wallY)*uy<14).length;
 const hp=stamina(army),foe=stamina(units);
 const front=army.filter(d=>depth(d)>span*.40).length;
 const made=army.filter(d=>(d.y-wallY)*uy<4).length;
 if(offensive){
  const a=offensive;
  a.peak=Math.max(a.peak,hp);
  if(front>=army.length*.30)a.engaged=true;
  const local=units.filter(d=>depth(d)>span*.32);
  if(!a.sample||gameTime-a.sample>=4000){
   a.history.push([gameTime,hp,foe]);a.sample=gameTime;
   if(a.history.length>6)a.history.shift();
  }
  const earlier=a.history[0];
  // Only compare our own strength over time. Enemy units can leave sight.
  const falling=hp<earlier[1]-Math.max(3,a.peak*.045);
  const emergency=front>12?breach:0;
  if(t4Fail(a.peak,hp,foe,a.engaged,local.length>=12,falling,emergency)){
   if(!a.weak)a.weak=gameTime;
  }else a.weak=0;
  if(a.weak&&gameTime-a.weak>=5000) {
   g2emit("REGROUP",[gameTime,waveNumber,hp,foe,front,breach]);
   rally={start:gameTime,best:made,last:gameTime};
   offensive=null;released=false;mustering=true;search=false;
   sortie=[];scouts=[];motionState=null;motionEpoch=0;motionSeen={};
  }
 }
 if(rally){
  if(made>rally.best+2){rally.last=gameTime;rally.best=made;}
  const stable=made>=Math.max(22,army.length*.73);
  if((stable||gameTime-rally.last>25000)&&gameTime-rally.start>=11000){
   g2emit("RALLIED",[gameTime,waveNumber,hp,made]);
   rally=null;mustering=false;
  }else{
   for(const d of army){
    const near=nearest(units,d);
    const dist=near?distance(near,d):Infinity;
    const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
    const side=(d.y-wallY)*uy;
    if(side<=1&&near&&dist<=range){
     g2order(orderDroidObj,d,DORDER_ATTACK,near);continue;
    }
    // Give units on the far side of the wall an open return lane.
    if(side>1)move(d,{x:(d.x<18?7:29)+d.id%3-1,y:wallY-3*Math.sign(uy)});
    else move(d,{x:5+Math.floor(d.id/2)%27,y:wallY-Math.sign(uy)*(3+d.id%5)});
   }
   return true;
  }
 }
 if(!released&&chosen&&crew.released){
  const atCapacity=countDroid(DROID_ANY,me)>=getDroidLimit(me)-5;
  if(!atCapacity)stallSince=0;
  else if(!stallSince)stallSince=gameTime;
  const a={health:hp,enemyHealth:foe,gate,breached:inside,fresh:fresh.length,upgraded:active.length,
   rail:active.filter(d=>anti.includes(d.weapons[0].id)).length,
   assault:active.filter(d=>burst.includes(d.weapons[0].id)).length,
   superBorg:fresh.filter(d=>d.body==="CyborgHeavyBody").length,
   loader:researched("R-Wpn-Cannon-ROF02"),damage:researched("R-Wpn-Cannon-Damage06"),
   twin:researched("R-Wpn-Cannon6TwinAslt"),retry:waveNumber>0,home:made,atCapacity,
   stalled:!!stallSince&&gameTime-stallSince>90000};
  const reason=t4Ready(a);
  if(reason||gameTime>=nextDecision){
   g2emit("ASSESS",[gameTime,reason,a]);nextDecision=gameTime+10000;
  }
  if(reason){
   released=true;mustering=false;waveNumber++;stallSince=0;
   offensive={peak:hp,history:[],weak:0,engaged:false};
   debug("COUNTER "+gameTime+" "+fresh.length+" "+active.length+" "+gate+" "+reason);
  }
 }
 return false;
}
