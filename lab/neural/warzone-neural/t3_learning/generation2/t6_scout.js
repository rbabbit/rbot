// Operate only on healthy ground combat units already released by the engineering plan.
const patrols=new Map();
let reconRound=0;
function searchLanes(all,ground,air){
 const live=new Map(all.map(d=>[d.id,d]));
 const hostile=ground.concat(air).filter(guns);
 const homeThreat=hostile.some(e=>depth(e)<24);
 for(const [id,s] of patrols){
  const d=live.get(id);
  if(!d){
   g2emit("SCOUT_END",[gameTime,id,"absent-or-repair"]);patrols.delete(id);continue;
  }
  if(!s.moved&&distance(d,s.from)>=2){
   s.moved=true;
   if(gameTime-s.start<30000)t5Plan.used("scout",[id,s.from.x,s.from.y,d.x,d.y,s.to.x,s.to.y]);
   g2emit("SCOUT_MOVE",[gameTime,id,d.x,d.y,s.start]);
  }
  if(s.back){
   if(depth(d)<18||gameTime-s.back>60000){
    patrols.delete(id);g2emit("SCOUT_END",[gameTime,id,depth(d)<18?"home":"released"]);
   }else if(d.order!==DORDER_MOVE&&gameTime-s.last>2000){
    if(g2order(orderDroidLoc,d,DORDER_MOVE,s.backTo.x,s.backTo.y))s.last=gameTime;
   }
   continue;
  }
  const near=nearest(hostile,d);
  const danger=near&&distance(near,d)<=Math.max(10,((Stats.Weapon[near.weapons[0].fullname]?.MaxRange||896)/128)+3);
  const contact=ground.filter(e=>distance(e,d)<=11);
  if(contact.length&&!s.contact){
   s.contact=true;scouted=true;
   g2emit("SCOUT_NEAR",[gameTime,id,d.x,d.y,contact.slice(0,8).map(e=>[e.id,e.weapons?.[0]?.id||"",e.x,e.y])]);
  }
  if(depth(d)>span*.6)scouted=true;
  if(danger||d.health<s.hp||homeThreat||distance(d,s.to)<4||gameTime-s.start>65000||released||
    (!s.moved&&gameTime-s.start>8500)){
   const back=[tile(12,s.side*.4),tile(8,0),home].find(p=>droidCanReach(d,p.x,p.y));
   if(back&&g2order(orderDroidLoc,d,DORDER_MOVE,back.x,back.y)){
    s.back=gameTime;s.last=gameTime;s.backTo=back;
    g2emit("SCOUT_BACK",[gameTime,id,d.x,d.y,back.x,back.y,d.health,!!danger]);
   }else patrols.delete(id);
  }else if(d.order!==DORDER_MOVE&&gameTime-s.last>=2500){
   if(g2order(orderDroidLoc,d,DORDER_MOVE,s.to.x,s.to.y))s.last=gameTime;
  }
 }
 if(crew.released&&!released&&!homeThreat&&!patrols.size&&gameTime>=nextRecon&&t6Intel.age()>25000){
  const pool=all.filter(d=>guns(d)&&!d.isVTOL&&d.canHitGround&&!isFlak(d)&&d.health>=92&&
   d.order!==DORDER_RECYCLE&&d.order!==DORDER_RTR&&d.order!==DORDER_ATTACK&&depth(d)<span*.5);
  if(pool.length>=4){
   const cost=d=>(d.body==="CyborgLightBody"?0:d.propulsion==="wheeled01"?1:d.propulsion==="HalfTrack"?2:4);
   pool.sort((a,b)=>cost(a)-cost(b)||depth(b)-depth(a)||a.id-b.id);
   const want=Math.min(1+t5Plan.pick("scout"),pool.length-2);
   const dir=reconRound%2?1:-1;
   for(const side of [dir*11,-dir*11,0].slice(0,want)){
    const target=tile(span-10,side);
    const i=pool.findIndex(d=>droidCanReach(d,target.x,target.y));
    if(i<0)continue;
    const d=pool.splice(i,1)[0];
    if(!g2order(orderDroidLoc,d,DORDER_MOVE,target.x,target.y))continue;
    patrols.set(d.id,{start:gameTime,last:gameTime,hp:d.health,from:{x:d.x,y:d.y},to:target,side});
    g2emit("SCOUT",[gameTime,d.id,d.x,d.y,target.x,target.y,want,d.weapons[0].id]);
   }
   if(patrols.size)reconRound++;
   nextRecon=gameTime+(patrols.size?50000:6000);
  }
 }
 scouts=Array.from(patrols.keys());
}
