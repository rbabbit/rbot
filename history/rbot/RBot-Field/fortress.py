from pathlib import Path
s=Path('guard.js').read_text().replace('"R-Vehicle-Metals02",','"R-Vehicle-Metals02","R-Vehicle-Armor-Heat02","R-Cyborg-Armor-Heat01",')
a=s.index(' const here=');b=s.index(' defendSky(idle)',a)
s=s[:a]+''' const here=enumStruct(me).filter(s=>s.y===wallY||s.y===innerY);
 const cells={};
 for(const s of here)cells[s.y*mapWidth+s.x]=s;
 for(const cell of plan){
  if(!idle.length)break;
  const {x,y}=cell,key=y*mapWidth+x,s=cells[key];
  if(s&&s.status===BUILT)continue;
  const owner=workers.find(d=>d.id===assigned[key]);
  if(owner&&[DORDER_BUILD,DORDER_HELPBUILD].includes(owner.order))continue;
  if(!isStructureAvailable(cell.kind,me)||spare()<50)continue;
  const d=nearest(idle,cell);
  if(s?orderDroidObj(d,DORDER_HELPBUILD,s):orderDroidBuild(d,DORDER_BUILD,cell.kind,x,y)){
   assigned[key]=d.id;idle.splice(idle.indexOf(d),1);
  }
 }
 for(const s of here.filter(s=>s.status===BUILT&&s.health<96).sort((a,b)=>a.health-b.health)){
  if(!idle.length)break;
  const d=nearest(idle,s);
  if(orderDroidObj(d,DORDER_REPAIR,s))idle.splice(idle.indexOf(d),1);
 }
'''+s[b:]
s=s.replace('let assigned={};','''// Offset the fallback gates so a breach never gives a straight run to production.
const innerY=wallY-Math.sign(uy)*11;
for(let i=0;i<29;i++){
 const x=i%2?32-Math.floor(i/2):4+i/2;
 plan.push({x,y:innerY,kind:x>=16&&x<=20?"A0HardcreteMk1Gate":x%3===1?"WallTower02":"A0HardcreteMk1Wall"});
}
let assigned={};''').replace('s.y!==wallY);','s.y!==wallY&&s.y!==innerY);')
s=s.replace(' if(!released&&assignGuard(army,enemies))return;', ''' // Keep a home guard when the enemy feeds reinforcements down one side.
 if(!released&&gameTime>970000&&army.length>=100&&!inside&&alarmActive){
  released=true;debug("COUNTER "+gameTime);
 }
 if(!released&&assignGuard(army,enemies))return;
 if(released){
  const reserves=army.filter(d=>(d.y-wallY)*uy<3).sort((a,b)=>depth(a)-depth(b)).slice(0,42);
  if(assignGuard(reserves,enemies)){
   for(const d of reserves)army.splice(army.indexOf(d),1);
   if(!army.length)return;
  }
 }''').replace('const army=all.filter','const army=all.filter')
s=s.replace('if(!released&&assignGuard(army,enemies))return;', 'if(!released&&gameTime<1080000&&assignGuard(army,enemies))return;')
Path('fort.js').write_text(s)
