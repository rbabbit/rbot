// Remember the actual starting economy, including mirrored spawn and module counts.
const essential=['A0LightFactory','A0CyborgFactory','A0PowerGenerator','A0ResourceExtractor','A0ResearchFacility','A0CommandCentre'];
const modulesByKind={A0LightFactory:'A0FacMod1',A0PowerGenerator:'A0PowMod1',A0ResearchFacility:'A0ResearchModule1'};
let blueprint=[],homeCounts='',dangerUntil=0;
function restore(workers,idle){
 const tasks=[],counts=[],risk=gameTime<dangerUntil;
 const bad=risk?enumRange(home.x,home.y,34,ENEMIES,true).filter(e=>e.type===DROID&&guns(e)):[];
 for(const [index,kind] of essential.entries()){
  const list=enumStruct(me,kind);
  if(!blueprint[index])blueprint[index]=list.map(s=>({kind,x:s.x,y:s.y,modules:s.modules||0,until:0}));
  const count=list.filter(s=>s.status===BUILT).length;
  counts.push(count);
  for(const p of blueprint[index]){
   const s=list.find(s=>s.x===p.x&&s.y===p.y);
   if(!idle.length)continue;
   const mod=modulesByKind[kind];
   const upgrade=s&&s.status===BUILT&&mod&&s.modules<p.modules;
   const damaged=s&&s.status===BUILT&&s.health<85;
   if(s&&s.status===BUILT&&!upgrade&&!damaged)continue;
   if(bad.some(e=>distance(e,p)<6))continue;
   const job=upgrade?mod:kind;
   if((upgrade||!s)&&(!isStructureAvailable(job,me)||gameTime<p.until||spare()<0))continue;
   const priority=count===0&&index<3?-10:index;
   tasks.push({p,s,job,score:priority+(s&&s.status!==BUILT?-2:damaged?6:upgrade?1:0)});
  }
 }
 if(counts.join()!=homeCounts){
  homeCounts=counts.join();debug('ECON '+gameTime+' '+homeCounts);
 }
 let budget=Math.min(idle.length,Math.max(1,Math.ceil(workers.length*.6)));
 for(const {p,s,job} of tasks.sort((a,b)=>a.score-b.score)){
  if(!budget)break;
  const d=nearest(idle,p);
  if(!droidCanReach(d,p.x,p.y))continue;
  let ok;
  if(!s||job!==p.kind){
   ok=orderDroidBuild(d,DORDER_BUILD,job,p.x,p.y);
   p.until=gameTime+8000;
   if(ok)debug('RESTORE '+[gameTime,job,p.x,p.y,d.id].join(' '));
  }else if(s.status!==BUILT)ok=orderDroidObj(d,DORDER_HELPBUILD,s);
  else ok=orderDroidObj(d,DORDER_REPAIR,s);
  if(ok){budget--;idle.splice(idle.indexOf(d),1);}
 }
}
