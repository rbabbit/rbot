from pathlib import Path
s=Path('reserved.js').read_text()
a=s.index('function airPlan(')
b=s.index(' if(gameTime>=progressAt)',a)
s=s[:a]+'''// Fly on move orders to the left edge before enabling Warzone's Alt-patrol.
let wing={},strikeAt=0,stageAt=0,cleared=false,baseSeen=false,dropSeen={};
function airPlan(units,foes){
 if(gameTime<airTick)return;
 airTick=gameTime+(raid?500:1500);
 const fleet=units.filter(d=>d.isVTOL&&guns(d)&&d.weapons[0].id===bomb);
 const armed=fleet.filter(d=>d.weapons[0].armed===100);
 const north=goal.y<home.y;
 const fromEdge=n=>north?n:mapHeight-1-n;
 const side=d=>fromEdge(d.y);
 const mid=Math.floor(mapWidth/2);
 const targets=foes.filter(o=>o.type===STRUCTURE&&side(o)<24);
 const tanks=foes.filter(o=>o.type===DROID&&guns(o));
 if(!raid&&armed.length>=100){raid=true;stageAt=gameTime;debug("AIR100 "+gameTime+" "+armed.length)}
 if(raid&&targets.length){baseSeen=true;lastBaseContact=gameTime}
 if(strikeAt&&baseSeen&&!cleared&&gameTime-lastBaseContact>15000&&fleet.some(d=>side(d)<24)){
  cleared=true;debug("CLEANUP "+gameTime)
 }
 let ready=0;
 for(const d of fleet){
  if(d.weapons[0].lastFired&&!dropSeen[d.id]){
   dropSeen[d.id]=1;debug("DROP "+gameTime+" "+d.id+" "+d.x+" "+d.y);
  }
  if(d.weapons[0].armed!==100){delete wing[d.id];continue}
  if(!raid){if(d.order!==DORDER_HOLD)orderDroid(d,DORDER_HOLD);continue}
  if(cleared&&!targets.length&&tanks.length){
   if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,nearest(tanks,d));
   continue;
  }
  if(wing[d.id]===2&&d.order===DORDER_PATROL)continue;
  if(side(d)<=26&&d.x<=12){wing[d.id]=1;ready++;continue}
  if(wing[d.id]!==1&&d.order!==DORDER_MOVE){
   orderDroidLoc(d,DORDER_MOVE,4+d.id%6,fromEdge(21+Math.floor(d.id/6)%5));
  }
 }
 if(!strikeAt&&raid&&(ready>=95||ready>=75&&gameTime-stageAt>42000)){
  strikeAt=gameTime;debug("STAGED "+gameTime+" "+ready+" "+armed.length);
 }
 if(strikeAt)for(const d of armed){
  if(wing[d.id]!==1||cleared&&!targets.length)continue;
  if(orderDroidLoc(d,DORDER_PATROL,mid,fromEdge(14))){
   wing[d.id]=2;raids++;if(raids<=3)debug("BOMB "+gameTime+" "+d.id+" "+mid+" "+fromEdge(14))
  }
 }
 if(raid&&!strikeAt&&gameTime%5000<500)debug("FORM "+gameTime+" "+ready+" "+armed.length);
'''+s[b:]
Path('flank.js').write_text(s)
