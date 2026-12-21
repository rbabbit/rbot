// One contextual bandit decision, using only observations from the first five minutes.
let policy=-1;
function chooseCommitment(army,foes,planes){
 if(policy<0&&gameTime>=300000){
  const ground=foes.filter(e=>e.type===DROID&&guns(e));
  const pressure=ground.filter(e=>depth(e)<span*.55);
  const x=[1,Math.min(1,army.length/100),Math.min(1,pressure.length/20),
    Math.min(1,ground.length/25),Number(planes.length>0||campSeen),
    Number(lastPressure>0),Number(scouted),Math.min(1,foes.filter(e=>e.type===STRUCTURE).length/10),
    Number(ground.some(e=>/Flame|Thermite/i.test(e.weapons[0].id))),
    Number(ground.some(e=>/Rocket|Lancer/i.test(e.weapons[0].id)))];
  const scores=weights.map(row=>row.reduce((v,w,i)=>v+w*x[i],0));
  policy=forced>=0?forced:scores.indexOf(Math.max(...scores));
  debug("LEARN "+JSON.stringify({x,policy,time:gameTime}));
 }
 if(!released&&((policy===1&&army.length>=60)||(policy===2&&gameTime>=480000&&army.length>=80))){
  released=true;debug("COMMIT "+gameTime);
 }
}
