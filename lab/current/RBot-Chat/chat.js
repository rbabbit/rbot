// Banter uses observations only. Do not call the game's random number generator.
const rbPhrases=PHRASES;
const rbPrevious="RBCHATMEM";
const rbChat={last:0,n:0,used:{},names:0,prev:[],factory:0,level:0,combat:0,seed:RBCHATSEED};
function rbLine(kind){
 const c=rbChat;
 if(c.n>=4||c.used[kind]||c.n&&gameTime-c.last<180000)return;
 const seen=rbPrevious.slice(1).match(/../g)||[];
 const pool=rbPhrases[kind];
 const label=String(playerData[1-me].name||"").replace(/[\x00-\x1f\x7f-\x9f\u200b-\u200f\u2028-\u202e\u2066-\u2069<>]/g,"").trim();
 const name=Array.from(label).slice(0,24).join("")||"Commander";
 const rank=p=>seen.lastIndexOf(p[0]);
 let options=pool.filter(p=>!c.names||!p[1].includes("@"));
 const best=Math.min(...options.map(rank));
 options=options.filter(p=>rank(p)===best);
 c.seed=(Math.imul(c.seed,1664525)+1013904223)>>>0;
 const pick=options[Math.floor(c.seed/4294967296*options.length)];
 const text=pick[1].replace(/@/g,()=>name);
 if(chat(ALL_PLAYERS,text)!==false){
  c.last=gameTime;c.n++;c.used[kind]=true;
  if(pick[1].includes("@"))c.names++;
  debug("RBSAID "+pick[0]);
 }
}
function battleChat(){
 if(!isMultiplayer||maxPlayers!==2||!playerData[1-me]||!playerData[1-me].isHuman||gameTime<5000)return;
 const c=rbChat;
 if(c.n>=4)return;
 if(!c.n&&gameTime<30000){
  c.factory=built(FACTORY).length+built(CYBORG_FACTORY).length;
  rbLine(({W:"afterWin",L:"afterLoss",R:"return"})[rbPrevious[0]]||"start");return;
 }
 const units=enumDroid(me).filter(guns);
 const foes=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true).filter(d=>d.type===DROID&&guns(d));
 const ground=foes.filter(d=>!d.isVTOL);
 const near=ground.filter(d=>Math.abs(d.y-wallY)<7);
 const plant=built(FACTORY).length+built(CYBORG_FACTORY).length;
 const lostFactory=plant<c.factory;c.factory=plant;
 const total=killed+losses;
 if(total!==c.level){c.level=total;c.combat=gameTime;}
 c.prev.push({t:gameTime,l:losses,ids:near.map(d=>d.id)});
 if(c.prev.length>7)c.prev.shift();
 const past=c.prev[0];
 const retreat=ground.filter(d=>past.ids.includes(d.id)&&(d.y-wallY)*uy>10).length>=5;
 if(c.last&&gameTime-c.last<180000)return;
 const can=k=>!c.used[k];
 const pressure=ground.length>=8&&killed<losses*2+30;
 if(lostFactory&&can("factory"))rbLine("factory");
 else if(losses-past.l>=9&&can("losses"))rbLine("losses");
 else if(ground.some(d=>depth(d)<15)&&can("breach"))rbLine("breach");
 else if(foes.some(d=>d.isVTOL)&&can("air"))rbLine("air");
 else if(pressure&&retreat&&can("withdraw"))rbLine("withdraw");
 else if(pressure&&units.some(d=>distance(d,goal)<16)&&can("base"))rbLine("base");
 else if(!released&&near.length>=4&&can("contact"))rbLine("contact");
 else if(released&&units.filter(d=>(d.y-wallY)*uy>3).length>=12&&can("advance")&&Math.max(...units.map(depth))<span-16&&killed<losses*2+30)rbLine("advance");
 else if(gameTime>720000&&gameTime-c.combat>180000&&units.length>30&&can("quiet"))rbLine("quiet");
}
setTimer("battleChat",2500);
