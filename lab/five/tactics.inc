// Match-local observations. The offline learner alone writes the persistent policy.
const policy5=POLICY_DATA;
let epoch5=-1,state5=null,selected5={},used5={},history5={},timed5=false;
function sample5(ground,foes){
 if(epoch5>=0&&gameTime-epoch5<12000)return;
 const positions=ground.map(depth).sort((a,b)=>a-b);
 const front=positions.length?positions[Math.floor(positions.length*.6)]:0;
 const homeHP=enumStruct(me).reduce((n,s)=>n+(depth(s)<Math.abs(wallY-home.y)-6?s.health/100:0),0);
 const breach=foes.filter(e=>e.type===DROID&&(e.y-wallY)*Math.sign(uy)<-3).length;
 if(state5){
  const delta=[killed-state5.k,losses-state5.l,Math.round(front-state5.f),
   Math.round(100*(homeHP-state5.hp)),state5.b-breach];
  for(const name of Object.keys(selected5)){
   const a=selected5[name];
   debug("MOVE5 "+[epoch5,name,a.key,a.act,used5[name]||0,...delta].join(" "));
  }
 }
 state5={f:front,k:killed,l:losses,hp:homeHP,b:breach};
 epoch5=gameTime;selected5={};used5={};
}
function choose5(name,context){
 if(!selected5[name]){
  const key=name+"."+(closeAssault?"close":rocketsSeen?"rockets":"other")+"."+context;
  const n=history5[key]||0;
  history5[key]=n+1;
  const prior=policy5.table[key]||0;
  // Opposite exploration orders on paired games. Never consult opponent identity.
  const act=policy5.train?(prior+policy5.phase+n+name.length)%2:prior;
  selected5[name]={key,act};
 }
 return selected5[name].act;
}
function mark5(name,n){used5[name]=(used5[name]||0)+n;}
function launch5(army,enemies){
 if(released||mustering||timed5||!chosen||breached||holding||!army.length)return;
 const normal=W.length?W[12]*1000:posture===1?350000:810000;
 const start=gameTime>=1068000?1080000:normal;
 const minimum=gameTime>=1068000?40:W.length?W[13]:posture===1?78:112;
 if(gameTime<start-12000||gameTime>=start||army.length<minimum-6)return;
 const near=enemies.filter(e=>e.type===DROID&&depth(e)<40).length;
 timed5=true;
 const now=choose5("timing",start===1080000?"late":"formed");
 mark5("timing",army.length);
 debug("LAUNCH5 "+gameTime+" "+now+" "+army.length);
 if(now)released=true;
}
