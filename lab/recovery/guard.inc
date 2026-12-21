// Intercept at the threatened entrance, then follow any breakthrough into the base.
let holding=false,interceptX=18;
function intercept(force,enemies){
 const sign=Math.sign(uy),z=d=>(d.y-wallY)*sign;
 const incoming=enemies.filter(e=>e.type===DROID&&z(e)<=10);
 const deep=incoming.filter(e=>z(e)<-3);
 if(deep.length||incoming.length>=6&&(!released||incoming.length>=12)){
  dangerUntil=gameTime+7000;
  const wave=deep.length?deep:incoming;
  const left=wave.filter(e=>e.x<18);
  const main=left.length*2>=wave.length?left:wave.filter(e=>e.x>=18);
  interceptX=Math.round(main.reduce((x,e)=>x+e.x,0)/main.length);
 }
 if(gameTime>=dangerUntil){holding=false;return false;}
 if(!holding)debug('RECALL '+[gameTime,force.length,incoming.length,deep.length].join(' '));
 holding=true;sortie=[];scouts=[];mustering=false;
 const focus=deep.length?deep:incoming;
 const borgs=focus.filter(e=>e.droidType===DROID_CYBORG);
 for(const d of force){
  const flame=['CyborgFlamer01','Cyb-Wpn-Thermite'].includes(d.weapons[0].id);
  const local=nearest(incoming,d),priority=nearest(flame&&borgs.length?borgs:focus,d);
  const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  const t=priority&&distance(priority,d)<=range?priority:local;
  if(t&&distance(t,d)<=range){orderDroidObj(d,DORDER_ATTACK,t);continue;}
  const target=priority||{x:interceptX,y:wallY};
  const x=clamp(target.x+d.id%7-3,4,32);
  const y=deep.length?target.y:wallY-sign*((flame?1:3)+d.id%3);
  move(d,{x,y});
 }
 return true;
}
