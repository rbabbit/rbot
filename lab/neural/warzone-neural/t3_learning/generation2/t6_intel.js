// All enemy enumeration in the T6 decision loop comes from Warzone's seen-only query.
// Retain plain summaries by object ID, never an engine handle for an unseen target.
const t6Intel=(()=>{
 const memory=new Map();
 let frame=[],v=Array(10).fill(0),last=-1e6,estimate=0,previous="",recent=-1e6;
 function observe(){
  const p=startPositions[me];
  frame=enumRange(p.x,p.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
   .filter(o=>o.player===1-me&&(o.type===DROID||o.type===STRUCTURE));
  for(const e of frame){
   const w=e.weapons?.[0]?.id||"";
   const mobile=e.type===DROID;
   const armed=!!w&&mobile&&!e.isVTOL;
   if(armed)last=gameTime;
   memory.set(e.id,{t:gameTime,armed,borg:armed&&e.droidType===DROID_CYBORG,
    flame:armed&&/flam|thermite/i.test(w),rocket:armed&&/rocket|lancer|missile/i.test(w),
    cannon:armed&&/cannon|railgun/i.test(w),air:mobile&&e.isVTOL,
    plant:!mobile&&[FACTORY,CYBORG_FACTORY,VTOL_FACTORY].includes(e.stattype),fort:!mobile&&!!w});
  }
  let b=0,a=0,f=0,r=0,c=0,air=0,plant=0,fort=0;
  for(const [id,k] of memory){
   const weight=1-(gameTime-k.t)/90000;
   if(weight<=0){memory.delete(id);continue;}
   if(k.armed)a+=weight;if(k.borg)b+=weight;if(k.flame)f+=weight;
   if(k.rocket)r+=weight;if(k.cannon)c+=weight;if(k.air)air+=weight;
   if(k.plant)plant+=weight;if(k.fort)fort+=weight;
  }
  estimate=b;
  const den=Math.max(1,a);
  v=[Math.min(1,a/60),b/den,f/den,c/den,r/den,Math.min(1,air/8),
     Math.min(1,plant/6),Math.min(1,fort/12),Math.max(0,1-(gameTime-last)/90000),Math.min(1,a/10)];
  const signature=[a>0,b>0,f>0,c>0,r>0,air>0,plant>0,fort>0].join(",");
  if(previous!==signature||gameTime-recent>=15000){
   g2emit("CONTACT",[gameTime,frame.length,v]);previous=signature;recent=gameTime;
  }
 }
 return {observe,features:()=>v,age:()=>gameTime-last,assault:()=>Math.round(estimate),
  current:()=>frame,clear:()=>{frame=[];},droids:()=>frame.filter(e=>e.type===DROID),
  structures:()=>frame.filter(e=>e.type===STRUCTURE),
  known:id=>memory.has(id),destroy:id=>memory.delete(id)};
})();
