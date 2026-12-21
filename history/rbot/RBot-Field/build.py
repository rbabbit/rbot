from pathlib import Path
import json,zipfile
p=Path('field.js')
s=Path('../Headless47/rbot3.js').read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
sub('// rbot |','// RBot Field |')
sub('"R-Defense-WallTower02","R-Struc-Factory-Upgrade01"','"R-Defense-WallTower02","R-Wpn-Cannon-Damage02","R-Wpn-Cannon-Accuracy01","R-Wpn-Cannon4AMk1","R-Struc-Factory-Upgrade01"')
sub('"R-Struc-Research-Upgrade02","R-Wpn-Cannon-Damage02","R-Defense-WallUpgrade03","R-Vehicle-Metals02","R-Struc-Research-Upgrade04","R-Wpn-Cannon-Accuracy01"', '"R-Struc-Research-Upgrade02","R-Vehicle-Metals02","R-Struc-RepairFacility","R-Vehicle-Body11","R-Vehicle-Prop-Halftracks","R-Defense-WallUpgrade03","R-Struc-Research-Upgrade04"')
sub('"R-Struc-Factory-Upgrade04","R-Vehicle-Body11"', '"R-Struc-Factory-Upgrade04","R-Vehicle-Metals03"')
sub('const weaponList=["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon1Mk1"];','''const sniper="Cannon4AUTOMk1";
const weaponList=["Cannon6TwinAslt","Cannon5VulcanMk1",sniper,"Cannon1Mk1"];''')
sub('const gun=weaponList.find(w=>componentAvailable(w));','''const main=weaponList.find(w=>componentAvailable(w));
 // Maintain a long-range battery even after assault cannon unlocks.
 let battery=forces.filter(d=>guns(d)&&d.weapons[0].id===sniper).length;''')
sub('  if(gun==="Cannon1Mk1"', '''  const gun=componentAvailable(sniper)&&battery<38?sniper:main;
  if(gun===sniper)battery++;
  if(gun==="Cannon1Mk1"''')
sub(' defendSky(idle);',''' defendSky(idle);
 // Keep repair queues off the two gate lanes.
 const facility="A0RepairCentre3";
 const shops=enumStruct(me,facility);
 if(idle.length&&isStructureAvailable(facility,me)&&shops.length<2&&spare()>330){
  const side=shops.length&&shops[0].x<18?1:-1;
  const dest={x:18+side*6,y:wallY-Math.sign(uy)*12};
  const truck=nearest(idle,dest);
  const loc=pickStructLocation(truck,facility,dest.x,dest.y);
  if(loc&&distance(loc,dest)<5&&orderDroidBuild(truck,DORDER_BUILD,facility,loc.x,loc.y))
   idle.splice(idle.indexOf(truck),1);
 }''')
sub('guns.length+i<24','guns.length+i<(gameTime<360000?6:24)')
sub(' const good=line.filter',' const good=line.filter')
sub('if(repair&&d.health<(rush?20:34))','if(repair&&d.health<(rush?20:released?34:55))')
sub('  if(!released&&!rush&&depth(d)>12&&gap<range-2){','''  // Fire from behind the wall instead of withdrawing from enemies outside it.
  const behind=(d.y-wallY)*uy<0;
  if(!released&&behind&&near&&(near.y-wallY)*uy>0&&gap<=range-.2){
   orderDroidObj(d,DORDER_ATTACK,near);
   continue;
  }
  if(!released&&!rush&&depth(d)>12&&gap<range-2){''')
sub('  const pos=tile(attack+(borg?2:0),lane);','''  // Spread the battery behind the forward gun line, with a clear route for repairs.
  const isBattery=d.weapons[0].id===sniper;
  const pos=tile(attack+(released?(borg?2:isBattery?-2:0):(isBattery?2.5:borg?3.5:1)),lane);''')
sub('  if(released&&near&&gap<14&&gap>6){','''  if(released&&near&&gap<range-.3){
   orderDroidObj(d,DORDER_ATTACK,near);continue;
  }
  if(released&&near&&gap<14&&gap>6){''')
p.write_text(s)
with zipfile.ZipFile('RBot-Field.wz','w',zipfile.ZIP_DEFLATED) as z:
 z.write(p,'multiplay/skirmish/field.js')
 z.writestr('multiplay/skirmish/field.json',json.dumps({'AI':{'js':'field.js','name':'RBot Field','tip':'RO 1v1 cannon and repair defence'}}))
