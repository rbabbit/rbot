from pathlib import Path
s=Path('push.js').read_text()
i=s.index('const researchPlan')
j=s.index('let completed=',i)
s=s[:i]+'''const researchPlan=[
 "R-Vehicle-Body11","R-Vehicle-Prop-Tracks","R-Cyborg-Metals01","R-Wpn-Cannon-Damage02","R-Struc-Factory-Upgrade01",
 "R-Struc-Research-Upgrade02","R-Wpn-Cannon-Accuracy01","R-Wpn-Cannon4AMk1","R-Wpn-Cannon-Damage04","R-Vehicle-Metals03",
 "R-Struc-Research-Upgrade04","R-Cyborg-Metals03","R-Struc-Factory-Upgrade03","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5",
 "R-Cyborg-Hvywpn-HPV","R-Cyborg-Hvywpn-Acannon","R-Vehicle-Metals04","R-Struc-RepairFacility","R-Struc-Power-Upgrade01",
 "R-Wpn-Cannon-Damage06","R-Wpn-Cannon-ROF03","R-Struc-Research-Upgrade06","R-Wpn-Cannon6TwinAslt",
 "R-Cyborg-Metals06","R-Vehicle-Metals06","R-Wpn-Cannon-Accuracy02","R-Wpn-Cannon-Damage09","R-Wpn-Cannon-ROF05","R-Cyborg-Metals09",
 "R-Defense-HardcreteGate","R-Defense-WallTower02"];
''' +s[j:]
s=s.replace('screen<55?420:100','screen<16?210:95').replace('screen>=72','screen>=26').replace('gameTime<240000?4:8','gameTime<620000?4:8')
a=s.index('  if(gun&&buildDroid')
b=s.index('\n',a)
s=s[:a]+'''  if(gun&&buildDroid(f,"Line "+gun,["Body11ABT","Body5REC","Body1REC"],["tracked01","HalfTrack","wheeled01"],0,0,gun))funds-=gun===sniper?305:210;'''+s[b:]
a=s.index('function maintain()')
b=s.index('let released=',a)
s=s[:a]+'''function maintain(){
 const idle=enumDroid(me,DROID_CONSTRUCT).filter(d=>![DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR].includes(d.order));
 if(!idle.length)return;
 defendSky(idle);
 const facility="A0RepairCentre3";
 const shops=enumStruct(me,facility);
 if(idle.length&&isStructureAvailable(facility,me)&&shops.length<2&&spare()>330){
  const dest=tile(20,shops.length?-7:7);
  const truck=nearest(idle,dest);
  const loc=pickStructLocation(truck,facility,dest.x,dest.y);
  if(loc)orderDroidBuild(truck,DORDER_BUILD,facility,loc.x,loc.y);
 }
}
'''+s[b:]
s=s.replace('if(gameTime>=nextRecon','if(false&&gameTime>=nextRecon')
a=s.index(' if(quiet()')
b=s.index(' const sorted=',a)
s=s[:a]+''' const armored=line.filter(d=>d.body==="Body11ABT"&&d.propulsion==="tracked01");
 if(!released&&(armored.length>=48||army.length>=132||gameTime>480000))released=true;
 if(released&&army.length<40&&enemies.length>60)released=false;
 if(gameTime>=nextRotate&&all.length>=140&&spare()>600){
  const replace=line.filter(d=>d.body!=="Body11ABT"&&depth(d)<40&&d.weapons[0].id==="Cannon1Mk1");
  for(const d of replace.slice(0,4))orderDroid(d,DORDER_RECYCLE);
  nextRotate=gameTime+8000;
 }
''' +s[b:]
s=s.replace('Math.max(48,tip+12)','Math.max(48,Math.min(tip+13,bulk+19))').replace('Math.min(36,span*.30)','Math.min(32,span*.26)')
s=s.replace('  if(!released&&!rush&&depth(d)>12&&gap<range-2){','  if(!released&&!rush&&depth(d)>12&&gap<range-1){')
a=s.index('  if(released&&gameTime>450000')
b=s.index('  if(search&&foes.length',a)
s=s[:a]+'''  // Drive through the retreating rocket screen, firing on the move.
  const pos=tile(attack+(borg?4:0),lane);
  if(released&&near&&gap<14&&depth(near)>=depth(d)-3){
   move(d,tile(Math.min(span+2,depth(near)+5),lane*.65+across(near)*.35));continue;
  }
''' +s[b:]
s=s.replace('  if(structure&&gap>range&&distance(d,structure)<range+1)','  if(structure&&gap>range&&distance(d,structure)<range+1)')
Path('armor.js').write_text(s)
