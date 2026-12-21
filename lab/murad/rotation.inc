// Fleet readiness measured before dispatch, retaining the repair order until healed.
let regroupSince=0,commitSince=0,highWater=0,coherentSince=0;
function rotateLine(ground,enemies,repair,inside){
 const combat=ground.filter(d=>d.canHitGround);
 const ready=combat.filter(d=>d.health>=75&&d.order!==DORDER_RTR);
 const field=combat.filter(d=>(d.y-wallY)*uy>4);
 const threatened=enemies.filter(e=>e.type===DROID);
 const broken=field.filter(d=>d.health<70);
 const loss=field.length>=14&&broken.length*2>=field.length;
 const outmatched=threatened.length>1.3*Math.max(16,field.length)&&field.length<65;
 const critical=highWater>=55&&ready.length<Math.max(32,highWater*.47);
 if(released&&!commitSince)commitSince=gameTime;
 if(released&&!regroupSince){
  highWater=Math.max(highWater,ready.length);
  if(inside||gameTime-commitSince>=17000&&(loss||critical||outmatched&&field.length>=12&&ready.length<75||combat.length<35)&&(!search||critical||loss)){
   regroupSince=gameTime;coherentSince=0;
   debug("FALLBACK "+[gameTime,field.length,broken.length,ready.length,threatened.length].join(" "));
  }
 }
 if(regroupSince){
  const together=ready.filter(d=>(d.y-wallY)*uy<3).length;
  if(together>=Math.max(78,combat.length*.68)&&!inside&&threatened.length<together*.84){
   if(!coherentSince)coherentSince=gameTime;
   if(gameTime-coherentSince>=5000){
    debug("COUNTER "+gameTime+" "+together);
    regroupSince=0;highWater=0;commitSince=gameTime;search=false;
   }
  }else coherentSince=0;
 }
 const send={};
 if(repair){
  const away=ground.filter(d=>d.order===DORDER_RTR&&d.health<96).length;
  const early=choose5("retreat",released&&!regroupSince?"push":"home");
  const limit=inside?40:regroupSince?87:released?(early?68:61):72;
  const injured=combat.filter(d=>d.health<limit&&d.order!==DORDER_RTR).sort((a,b)=>a.health-b.health);
  const room=Math.max(0,Math.floor(combat.length*(regroupSince ? .78 : inside ? .22 : .44))-away);
  for(const d of injured.slice(0,room))send[d.id]=true;
  if(injured.length)mark5("retreat",Math.min(room,injured.length));
 }
 return send;
}
function shelter(army,enemies){
 for(const d of army){
  const offset=(d.y-wallY)*uy;
  const rank={x:5+Math.floor(d.id/2)%27,y:wallY-Math.sign(uy)*(2+d.id%5)};
  const near=nearest(enemies,d);
  if(offset<=1&&near&&distance(d,near)<=Stats.Weapon[d.weapons[0].fullname].MaxRange/128){
   orderDroidObj(d,DORDER_ATTACK,near);continue;
  }
  if(offset>3)move(d,{x:d.x<18?7:29,y:wallY-3*Math.sign(uy)});
  else if(distance(d,rank)>3)move(d,rank);
 }
}

