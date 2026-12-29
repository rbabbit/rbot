// The only two changes of main-force intent are launch and withdraw.
// A zero keeps the current stance. A rally uses the original T4 gate routine.
let policyClock=0, priorForce=null, intentSince=0;
function timingChance(x,phase) {
 const n=timingBrain;
 const h=n.w.map((r,i)=>Math.tanh(r.reduce((v,k,j)=>v+k*x[j],n.b[i])));
 const direct=x.reduce((v,k,j)=>v+n.skip[j][phase]*k,n.c[phase]);
 const z=h.reduce((v,k,j)=>v+n.head[j][phase]*k,direct);
 return .003+.994/(1+Math.exp(-z));
}
function timingStep(army,units,inside,fresh,active,gate,hp,foe,front,made,breach){
 if(!chosen||!crew.released||rally||!army.length||gameTime<policyClock)return;
 policyClock=gameTime+10000;
 const phase=Number(!!offensive);
 const elapsed=intentSince?gameTime-intentSince:gameTime;
 const x=[gameTime/900000-1,hp/70-1,fresh.length/65-1,active.length/40,
  fresh.filter(d=>d.body==="CyborgHeavyBody").length/30,
  active.filter(d=>burst.includes(d.weapons[0].id)).length/25,
  active.filter(d=>anti.includes(d.weapons[0].id)).length/20,
  +researched("R-Wpn-Cannon-ROF02"),+researched("R-Wpn-Cannon-Damage06"),
  +researched("R-Wpn-Cannon6TwinAslt"),(playerPower(me)-queuedPower(me))/3500,
  gate/40,breach/12,+inside,foe/70,front/60,made/70,
  priorForce?(hp-priorForce.hp)/18:0,priorForce?(foe-priorForce.foe)/30:0,
  elapsed/180000,offensive?hp/Math.max(1,offensive.peak):1,
  countDroid(DROID_ANY,me)/Math.max(1,getDroidLimit(me)),+!!waveNumber,
  army.reduce((v,d)=>v+depth(d),0)/(army.length*span)
 ].map(v=>Math.max(-2,Math.min(2,v)));
 priorForce={hp,foe};
 const p=timingChance(x,phase);
 // Separate reproducible policy sampling. Do not advance the engine's RNG.
 timingRandom=timingRandom*16807%2147483647;
 const u=timingRandom/2147483647,change=u<p;
 const intent=change?(phase?"withdraw":"attack"):(phase?"continue":"hold");
 if(change){
  intentSince=gameTime;
  if(phase){
   g2emit("REGROUP",[gameTime,waveNumber,hp,foe,front,breach]);
   rally={start:gameTime,best:made,last:gameTime};
   offensive=null;released=false;mustering=true;search=false;
   sortie=[];scouts=[];motionState=null;motionEpoch=0;motionSeen={};
  }else{
   released=true;mustering=false;waveNumber++;
   offensive={peak:hp,engaged:false};
   debug("COUNTER "+gameTime+" "+fresh.length+" "+active.length+" "+gate+" neural");
  }
 }
 g2emit("TIMING",[gameTime,phase,x,p,u,+change,intent,+released,waveNumber]);
}
