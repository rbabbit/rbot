// Replay imitation for the south slot only. Never reads the other player's build queue.
const issued=[0,0], formed=[[],[]], study=new Set(), lastMove=new Map();
const pending=new Map(),rally=new Map();
const minPush=120;
const opener=recording.moves.findIndex(([t,cmd,x,y,g])=>cmd===2&&recording.groups[g].length>=minPush);
let buildIdx=0,site=null,lastReport=0,wave=null,serial=0;
const report=(k,r)=>dump(k+"@"+JSON.stringify(r));
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
function eventStartLevel(){setTimer("southTick",250);}
function eventDroidBuilt(d,f){
 if(d.player!==me||!d.weapons.length)return;
 const m=+(d.droidType===DROID_CYBORG);
 if(f)pending.delete(f.id);
 // Spread across the home half, flamers in front. Do not send rally orders towards the enemy.
 const j=formed[m].length;
 rally.set(d.id,{x:8+(j*7)%21,y:(m?93:101)+Math.floor(j/21)%6});
 formed[m].push(d.id);
 report("SBUILT",[gameTime,d.id,m,d.body,d.propulsion,d.weapons[0].id,f?f.id:null]);
}
function eventResearched(r,lab,p){if(p===me&&gameTime>100)report("STECH",[gameTime,r.id]);}
function eventStructureBuilt(s,d){if(s.player===me)report("SSITE",[gameTime,s.id,s.x,s.y]);}
function factories(){
 for(const m of [1,0]){
  const [body,prop,gun]=recording.models[m];
  if(!componentAvailable(undefined,gun)||(!m&&(!componentAvailable(undefined,body)||!componentAvailable(undefined,prop))))continue;
  for(const f of enumStruct(me,m?CYBORG_FACTORY:FACTORY)){
   if(f.status!==BUILT||(!m&&!f.modules))continue;
   // ModeQueue leaves a brief interval when the engine still reports the factory idle.
   // Reserve it immediately. Clear on completion or retry a lost command after idle confirmation.
   const ticket=pending.get(f.id);
   if(!structureIdle(f)){if(ticket)ticket.busy=true;continue;}
   if(ticket){
    if(gameTime-ticket.time<3000)continue;
    if(ticket.busy){
     if(!ticket.idleSince)ticket.idleSince=gameTime;
     if(gameTime-ticket.idleSince<1500)continue;
    }
    pending.delete(f.id);
    issued[m]--;
    report("SRETRY",[gameTime,m,f.id,ticket.time]);
   }
   if((recording.orders[m][issued[m]]??recording.end)>gameTime)continue;
   if(buildDroid(f,m?"Flamer Cyborg":"Light Cannon Cobra Half-tracks",body,prop,0,0,gun)){
    pending.set(f.id,{time:gameTime});
    report("SORDER",[gameTime,m,issued[m],f.id,recording.orders[m][issued[m]]??null]);issued[m]++;
   }
  }
 }
 const labs=enumStruct(me,RESEARCH_LAB).filter(s=>s.status===BUILT&&structureIdle(s));
 for(let n=0;n<recording.lab.length&&labs.length;n++){
  const [t,k]=recording.lab[n];
  if(t>gameTime)break;
  const r=getResearch(k,me);
  if(r.done||r.started||study.has(k))continue;
  if(pursueResearch(labs[0],k)){study.add(k);report("SLAB",[gameTime,k,labs.shift().id]);}
 }
}
function construction(trucks){
 const list=recording.builds;
 if(buildIdx<list.length&&gameTime>=list[buildIdx][0]&&(!site||site.line||site.key==="move")){
  const [t,k,x,y,x2,y2]=list[buildIdx++];
  const key=k==="Sys-SensoTower02"&&!isStructureAvailable(k)?"Sys-SensoTower01":k;
  if(key==="move"){
   for(const d of trucks)if(droidCanReach(d,x,y))orderDroidLoc(d,DORDER_MOVE,x,y);
   return;
  }
  site={key,x,y,x2,y2,start:gameTime,last:0,line:x2!==x};
 }
 if(!site)return;
 const {key,x,y}=site;
 const at=enumStruct(me).find(s=>s.x===x&&s.y===y);
 if((at&&at.status===BUILT)||gameTime-site.start>40000||!isStructureAvailable(key)&&!at){
  if(site.line&&x<site.x2){site.x++;site.last=0;site.start=gameTime;}
  else site=null;
  return;
 }
 if(gameTime-site.last<2500)return;
 site.last=gameTime;
 for(const d of trucks){
  if(!droidCanReach(d,x,y)||d.order===DORDER_HELPBUILD||d.order===DORDER_BUILD)continue;
  if(at)orderDroidObj(d,DORDER_HELPBUILD,at);
  else orderDroidBuild(d,DORDER_BUILD,key,x,y);
 }
}
function advance(team,x,y){
 let n=0;
 for(const d of team){
  const prev=lastMove.get(d.id);
  if(prev&&prev.x===x&&prev.y===y&&gameTime-prev.t<3000)continue;
  if(droidCanReach(d,x,y)&&orderDroidLoc(d,DORDER_MOVE,x,y)){
   lastMove.set(d.id,{t:gameTime,x,y});n++;
  }
 }
 return n;
}
function attack(team){
 const targets=enumRange(startPositions[me].x,startPositions[me].y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
    .filter(o=>o.type===STRUCTURE||(o.type===DROID&&!o.isVTOL));
 const goal=startPositions[1-me];
 const target=targets.filter(o=>o.type===STRUCTURE).sort((a,b)=>dist(a,goal)-dist(b,goal))[0]||targets[0];
 if(!target)return advance(team,goal.x,goal.y);
 let n=0;
 for(const d of team)if(orderDroidObj(d,DORDER_ATTACK,target))n++;
 return n;
}
function rallyHome(d){
 const p=rally.get(d.id);
 if(!p||dist(d,p)<4)return;
 const last=lastMove.get(d.id);
 if(last&&last.x===p.x&&last.y===p.y&&(d.order===DORDER_MOVE||gameTime-last.t<3500))return;
 advance([d],p.x,p.y);
}
function startWave(ready){
 const [t,cmd,x,y,g]=recording.moves[opener];
 const force=ready.filter(d=>droidCanReach(d,x,y));
 if(force.length<minPush)return;
 const members=new Map();
 for(const d of force){
  if(orderDroidLoc(d,DORDER_MOVE,x,y)){
   members.set(d.id,d.y);
   lastMove.set(d.id,{x,y,t:gameTime});
  }
 }
 wave={num:++serial,started:gameTime,cursor:opener+1,members,initial:new Set(members.keys()),clock:t,last:gameTime,lastSweep:0,
       crossed:new Set(),advanced:new Set(),lastEvidence:0};
 report("SPUSH",[gameTime,serial,x,y,force.length,force.filter(d=>members.has(d.id)).map(d=>[d.id,d.x,d.y,d.weapons[0].id])]);
 report("SMOVE",[gameTime,t,cmd,x,y,recording.groups[g].length,force.length,members.size]);
}
function commandArmy(troops){
 const mid=Math.floor(mapHeight/2);
 if(wave&&!troops.some(d=>wave.members.has(d.id))){
  report("SREGROUP",[gameTime,wave.num,"lost"]);wave=null;
 }
 if(!wave){
  // A production request or a unit still stuck at a factory cannot count towards a push.
  const ready=troops.filter(d=>d.y>=mid&&d.y<=113);
  if(ready.length>=minPush)startWave(ready);
  if(!wave)for(const d of troops)rallyHome(d);
  return;
 }
 // Casualties do not recall an attack in progress. Reinforce only a live army.
 const committed=[];
 for(const d of troops){
  if(!wave.members.has(d.id)){
   if(troops.length>=minPush&&d.y<=113)wave.members.set(d.id,d.y);
   else {rallyHome(d);continue;}
  }
  committed.push(d);
  if(!wave.initial.has(d.id))continue;
  if(wave.members.get(d.id)-d.y>=4)wave.advanced.add(d.id);
  if(d.y<mid)wave.crossed.add(d.id);
 }
 if(gameTime-wave.lastEvidence>=5000){
  report("SADVANCE",[gameTime,wave.num,wave.advanced.size,wave.crossed.size,committed.length]);
  wave.lastEvidence=gameTime;
 }
 // Follow the large-force manoeuvre on a relative clock. Ignore early rushes, rally
 // clicks and late splinter groups. A recorded full withdrawal ends this wave.
 const elapsed=gameTime-wave.last;
 wave.last=gameTime;
 wave.clock+=elapsed;
 let move=null;
 while(wave.cursor<recording.moves.length&&recording.moves[wave.cursor][0]<=wave.clock){
  const sample=recording.moves[wave.cursor++],ids=recording.groups[sample[4]];
  if(ids.length<minPush&&sample[1]!==3)continue;
  if(sample[1]===2&&sample[3]>=mid){
   report("SREGROUP",[gameTime,wave.num,"return"]);
   wave=null;
   for(const d of troops)rallyHome(d);
   return;
  }
  move=sample;
 }
 if(move){
  const [t,cmd,x,y,g]=move;
  const n=cmd===3?attack(committed):advance(committed,x,y);
  report("SMOVE",[gameTime,t,cmd,x,y,recording.groups[g].length,committed.length,n]);
 }
 if(wave.clock>=recording.end&&gameTime-wave.lastSweep>=5000){
  wave.lastSweep=gameTime;
  report("SEXTEND",[gameTime,attack(committed)]);
 }
}
function southTick(){
 if(gameTime<8000)return;
 factories();
 const own=enumDroid(me);
 construction(own.filter(d=>d.droidType===DROID_CONSTRUCT).slice(0,4));
 const troops=own.filter(d=>d.health>0&&d.order!==DORDER_RECYCLE&&d.order!==DORDER_RTR&&
   (d.weapons?.[0]?.id==="Cannon1Mk1"||d.weapons?.[0]?.id==="CyborgFlamer01"));
 commandArmy(troops);
 if(gameTime-lastReport>=15000){
  lastReport=gameTime;report("SSTATE",[gameTime,issued,formed.map(a=>a.length),troops.length,wave?wave.num:0]);
 }
}
