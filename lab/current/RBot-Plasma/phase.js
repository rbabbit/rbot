const plasmaGun="Laser4-PlasmaCannon",fort="PillBox5",station="Emplacement-PlasmaCannon";
const plasmaUnit=d=>d&&guns(d)&&d.weapons[0].id===plasmaGun;
let wallDone=false, dangerEnd=0, nextTruck=0, nextSite=0, readyWave=false, nextStep=0;
const rear=n=>wallY-Math.sign(uy)*n;
const fortSites=[];
for(const row of [11,9,7,5,3]){
 for(const x of [10,17,26,12,20,24,14,22,5,31])fortSites.push({x,y:rear(row)});
}
function shelterBuild(idle){
 const bays=built(repairBay).length;
 const bunkers=enumStruct(me,fort), turrets=enumStruct(me,station);
 const found=bunkers.filter(s=>s.status===BUILT).length;
 debug("FORT "+gameTime+" "+found+" "+turrets.filter(s=>s.status===BUILT).length+" "+bays);
 const plasma=isStructureAvailable(station,me)&&turrets.length<3;
 const kind=plasma?station:fort;
 const sites=plasma?[11,25,18,14,22].map(x=>({x,y:rear(20)})):fortSites;
 const structures=plasma?turrets:bunkers;
 if(!isStructureAvailable(kind,me))return;
 const unfinished=structures.filter(s=>s.status!==BUILT);
 for(const s of unfinished){
  if(!idle.length)return;
  const d=nearest(idle,s);
  if(orderDroidObj(d,DORDER_HELPBUILD,s))idle.splice(idle.indexOf(d),1);
 }
 if(!idle.length||gameTime<nextSite||unfinished.length>=2||spare()<(plasma?520:260))return;
 for(const p of sites){
  if(structures.some(s=>s.x===p.x&&s.y===p.y)||enumRange(p.x,p.y,11,ENEMIES,true).some(guns))continue;
  const d=nearest(idle,p);
  if(orderDroidBuild(d,DORDER_BUILD,kind,p.x,p.y)){
   idle.splice(idle.indexOf(d),1);nextSite=gameTime+4800;break;
  }
 }
}
function plasmaFight(group,foes){
 if(!group.length){readyWave=false;return}
 if(!readyWave&&group.length>=25){
  readyWave=true;debug("LAUNCH25 "+gameTime+" "+group.length);
 }
 if(gameTime<nextStep)return;
 nextStep=gameTime+1500;
 let aiming=0,repairing=0;
 for(const d of group){
  if(d.order===DORDER_RTR)repairing++;
  const target=nearest(foes.filter(o=>distance(d,o)<=9.7),d);
  if(target){
   aiming++;
   if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,target);
   continue;
  }
  if(d.order===DORDER_ATTACK||d.order===DORDER_MOVE)continue;
  if(!readyWave){move(d,{x:10+d.id%17,y:rear(12+d.id%3)});continue}
  const p=nearest(foes,d)||goal;
  const r=Math.max(1,distance(d,p)),step=Math.min(5,r);
  move(d,{x:Math.round(d.x+(p.x-d.x)*step/r),y:Math.round(d.y+(p.y-d.y)*step/r)});
 }
 debug("PLGROUP "+gameTime+" "+group.length+" "+aiming+" "+repairing);
}
