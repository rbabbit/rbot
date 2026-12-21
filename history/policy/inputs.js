// Shared feature extraction for observing recorded orders and running the game.
// Layout: id, tile x, tile y, health %, weapon, order, lastFired, reload %, range.
function inputs(d,friends,enemies,sign,time,front){
 const x=d[1],y=d[2],r=d[8];
 let near=256, local=0, ahead=0, pressure=0, targets=0, enemyRange=0, closestY=y;
 for(const e of enemies){
  const dx=e[1]-x,dy=e[2]-y,k=dx*dx+dy*dy;
  if(k>225)continue;
  local++;
  if(k<=e[8]*e[8])pressure++;
  if(k<=r*r)targets++;
  if(k<near){near=k;enemyRange=e[8];closestY=e[2];}
 }
 if(!local)return null;
 let support=0,screen=0;
 for(const a of friends){
  if(a[0]===d[0])continue;
  const dx=a[1]-x,dy=a[2]-y,k=dx*dx+dy*dy;
  if(k>144)continue;
  support++;
  if(sign*dy>0)ahead++;
  if(k<36)screen++;
 }
 return [d[3],Math.sqrt(near)-r,Math.sqrt(near)-enemyRange,pressure,targets,local,support,
   screen,ahead,sign*(y-front),sign*(closestY-y),sign>0?y:149-y,
   d[6]>0?Math.min(5000,Math.max(0,time-d[6])):5000,d[7]<0?100:d[7],
   d[4].startsWith("Cyb")?1:0,local/(1+support)];
}
