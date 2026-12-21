// Keep the moving column committed until its main body has engaged.
// Use scalar observations only. Never store game objects across callbacks.
let regroupSince=0,frontPhase="forming",breakSince=0,arrived=false;
let columnPeak=0,stagedPeak=0,lastGrowth=0,launchAt=0,stableAt=0;
let exchanges=[];
function beginColumn(size){
 frontPhase="deploy";arrived=false;breakSince=0;columnPeak=size;
 launchAt=gameTime;exchanges=[];regroupSince=0;stableAt=0;
 debug("DEPLOY "+gameTime+" "+size);
}
function rotateLine(ground,enemies,repair,inside){
 const combat=ground.filter(d=>d.canHitGround);
 const active=combat.filter(d=>d.order!==DORDER_RTR||d.health>=96);
 const enemy=enemies.filter(e=>e.type===DROID);
 const gap=d=>(d.y-wallY)*uy;
 const beyond=active.filter(d=>gap(d)>4);
 const committed=active.reduce((n,d)=>n+.45+.0055*d.health,0);
 const homeReady=active.filter(d=>d.health>=65&&gap(d)<4).length;
 const field=beyond.length;
 const advancing=released&&!regroupSince;
 if(advancing){
  if(frontPhase==="forming")beginColumn(active.length);
  columnPeak=Math.max(columnPeak,active.length);
  exchanges.push({t:gameTime,k:killed,l:losses});
  while(exchanges.length>1&&exchanges[1].t<=gameTime-18000)exchanges.shift();
  const casualties=losses-exchanges[0].l,success=killed-exchanges[0].k;
  if(!arrived&&field>=active.length*.55&&field>=8){
   arrived=true;frontPhase="march";
  }
  const contact=arrived&&enemy.length>0&&(casualties>0||success>0||
    enemy.some(e=>gap(e)>0&&beyond.some(d=>(d.x-e.x)**2+(d.y-e.y)**2<=100)));
  if(contact)frontPhase="engaged";
  const losing=casualties>=5&&casualties>success*1.4+2;
  const depleted=active.length<columnPeak*.48;
  const broken=beyond.filter(d=>d.health<55).length>=Math.max(8,field*.55);
  const overrun=enemy.length>committed*1.35;
  const failing=frontPhase==="engaged"&&losing&&(depleted||overrun||broken);
  if(!failing)breakSince=0;
  else if(!breakSince)breakSince=gameTime;
  // Base interception has priority. Do not recall everyone for a stray scout.
  if((breakSince&&gameTime-breakSince>=6000)||(inside&&enemy.filter(e=>gap(e)<-3).length>=8&&field>10)){
   frontPhase="rally";regroupSince=gameTime;search=false;stableAt=0;
   lastGrowth=gameTime;stagedPeak=homeReady;
   debug("FALLBACK "+[gameTime,active.length,field,enemy.length,casualties,success].join(" "));
  }
 }
 if(regroupSince){
  if(homeReady>stagedPeak+2){lastGrowth=gameTime;stagedPeak=homeReady;}
  const stalled=gameTime-lastGrowth>25000||gameTime-regroupSince>=75000;
  const factories=built(FACTORY).length+built(CYBORG_FACTORY).length;
  const reachable=Math.max(1,Math.floor(combat.length*(stalled ? .50 : .77)));
  const desired=Math.min(reachable,Math.max(22,Math.ceil(enemy.length*.85)+factories*3));
  const safe=!inside&&homeReady>=desired&&active.length>=Math.min(22,combat.length);
  if(!safe)stableAt=0;
  else if(!stableAt)stableAt=gameTime;
  const escape=!inside&&gameTime-regroupSince>=90000&&active.length>0;
  if((stableAt&&gameTime-stableAt>=4000&&gameTime-regroupSince>=11000)||escape){
   debug("COUNTER "+[gameTime,homeReady,desired,gameTime-regroupSince,+escape].join(" "));
   beginColumn(active.length);
  }
 }
 const send={};
 if(!repair)return send;
 const pushing=released&&!regroupSince;
 const away=combat.length-active.length;
 const early=choose5("retreat",pushing?"push":"home");
 // Short trips during home defence, a single service queue on attack.
 const priority=d=>inside?35:regroupSince?79:!pushing?67:
    gap(d)>4?(early?34:29):53;
 const injured=active.filter(d=>d.health<priority(d)).sort((a,b)=>a.health-b.health||a.id-b.id);
 const capacity=regroupSince?repair*4:pushing?repair:repair*3;
 const available=Math.min(capacity-away,active.length-Math.ceil(combat.length*(pushing ? .88 : .60)));
 if(available>0&&injured.length){
  mark5("retreat",Math.min(available,injured.length));
  for(const d of injured.slice(0,available))send[d.id]=true;
 }
 return send;
}

