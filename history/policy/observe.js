function rbObserve(){
 for(let p=0;p<2;p++){
  const all=enumDroid(p);
  const units=all.filter(d=>d.weapons.length&&d.canHitGround);
  for(let i=0;i<units.length;i+=10){
   debug("RB@"+JSON.stringify([gameTime,p,all.length,units.slice(i,i+10).map(d=>[d.id,d.x,d.y,Math.round(d.health),d.weapons[0].id,d.order,d.weapons[0].lastFired,d.weapons[0].armed])]));
  }
 }
}
setTimer("rbObserve",500);
