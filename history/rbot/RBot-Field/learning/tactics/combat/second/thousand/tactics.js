// One allocation ledger per decision tick. No game objects retained.
let allocatedFire={},spread=0;
function allocate(force){
 allocatedFire={};
 if(!W.length||!force.length)return;
 const depths=force.map(depth).sort((a,b)=>a-b);
 spread=depths[Math.floor(depths.length*.6)];
}
function claim(d,e){
 if(!orderDroidObj(d,DORDER_ATTACK,e))return false;
 allocatedFire[e.id]=(allocatedFire[e.id]||0)+1;
 orders[1]++;
 return true;
}
// Residual controller. Only normal visible contacts and friendly telemetry enter the policy.
let mode=-1,W=[],lastFrame=0,losses=0,orders=[0,0,0,0],killed=0,recentLoss=0;
function eventDestroyed(o){
 if(o.type!==DROID)return;
 if(o.player===me){losses++;recentLoss++;}
 else if(o.player===1-me)killed++;
}
function perceive(force,targets){
 if(!chosen)return;
 const ground=targets.filter(e=>e.type===DROID);
 if(mode<0||mode===2){
  const flame=thermalSeen||ground.some(d=>/Flam|Thermite/i.test(d.weapons[0].id));
  const missile=rocketsSeen||ground.some(d=>/Rocket|Lancer/i.test(d.weapons[0].id));
  mode=flame?3:missile?0:scouted&&pressureHistory>0&&pressureHistory<10?4:ground.length>=10&&!campSeen?1:2;
  // Keep the undefeated north baseline for heavy contact.
  W=uy>0&&(mode===0||mode===1)?[]:net[mode]||[];
 }
 allocate(force);
 if(gameTime-lastFrame>=10000){
  const avg=force.reduce((n,d)=>n+depth(d),0)/Math.max(1,force.length);
  debug("XP "+[gameTime,mode,force.length,ground.length,Math.round(avg),killed,losses,...orders].join(" "));
  lastFrame=gameTime;recentLoss=0;
 }
}
function hardpoint(k){
 const offset=W.length>17?W[17]:0;
 const setback=W.length>18?W[18]:3;
 const column=(k*7+offset)%12;
 return {x:5+column*2,y:wallY-Math.sign(uy)*(setback+3*Math.floor(k/12))};
}
function localOrder(d,near,gap,range,lane,targets,army,buildings){
 if(!W.length||!released||!near||gap>16||depth(d)<10)return false;
 if((d.y-wallY)*uy<2&&gap>5)return false;
 let friends=0,hostile=0,best=null,cost=1e6;
 for(const f of army)if((f.x-d.x)**2+(f.y-d.y)**2<64)friends++;
 for(const e of targets){
  const dd=(e.x-d.x)**2+(e.y-d.y)**2;
  if(dd<100)hostile++;
  if(dd>range*range)continue;
  // Penalise redundant fire on a target already covered by nearby allies.
  const load=(allocatedFire[e.id]||0)/Math.max(1,e.health/20);
  const value=W[19]*Math.max(0,load-1)+dd/(range*range)+W[7]*e.health*.01+(e.type===STRUCTURE?W[8]:0);
  if(value<cost){cost=value;best=e;}
 }
 const advantage=(friends-hostile)/(friends+hostile+1);
 const exposed=Math.max(0,Math.min(1,(depth(d)-spread-4)/10));
 const risk=W[20]*exposed+W[0]+W[1]*(1-d.health*.01)-W[2]*advantage+W[3]*(1-gap/range)+W[4]*Math.min(1,recentLoss/10);
 const side=clamp(lane*W[5]+across(near)*(1-W[5]),-13,13);
 if(risk>0&&gap<=range+1&&depth(d)>16){
  const p=tile(depth(d)-W[6],across(d)*.8+side*.2);
  if(droidCanReach(d,p.x,p.y)&&orderDroidLoc(d,DORDER_MOVE,p.x,p.y)){orders[0]++;return true;}
 }
 if(best&&risk>W[9]&&claim(d,best))return true;
 const advance=W[10]+W[11]*advantage-W[21]*exposed;
 const p=tile(Math.max(depth(d)-2,depth(near)+advance),side);
 if(distance(d,p)<1.6)return false;
 if(droidCanReach(d,p.x,p.y)&&orderDroidLoc(d,DORDER_MOVE,p.x,p.y)){orders[2]++;return true;}
 return false;
}
