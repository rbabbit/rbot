from pathlib import Path
import json,re
s=Path('assault.js').read_text()
def focus(s,targets):
 return re.sub('const topics=\\[.*?\\].concat\\(goals\\)', 'const topics='+json.dumps(targets)+'.concat(goals)',s)
fast=['R-Struc-Research-Upgrade06','R-Wpn-Cannon5','R-Vehicle-Body05','R-Vehicle-Prop-Halftracks','R-Defense-HardcreteGate','R-Defense-WallTower02','R-Vehicle-Metals03','R-Struc-Factory-Upgrade04','R-Struc-RepairFacility','R-Wpn-Cannon6TwinAslt','R-Struc-Power-Upgrade01','R-Wpn-Cannon-ROF03','R-Wpn-Cannon-Damage06','R-Vehicle-Metals05','R-Wpn-Cannon-Accuracy01','R-Wpn-Cannon-Damage07']
quick=focus(s,fast).replace('long.length>=52','long.length>=62').replace('gameTime>=900000','gameTime>=1000000').replace('army.length>=115','army.length>=106')
Path('fast.js').write_text(quick)
concentrate=s.replace('if(rocketsSeen||!W.length||!released','if(rocketsSeen||!W.length||!released')
# Close inside the rocket line in a moving formation, concentrate splash damage.
concentrate=concentrate.replace('  if(localOrder(d,near,', '''  if(rocketsSeen&&released&&near&&gap<16){
   if(gap>range-1||gap>4.5&&depth(d)<bulk+3){
    move(d,tile(Math.min(bulk+10,depth(near)+1),lane*.4+across(near)*.6));continue;
   }
   orderDroidObj(d,DORDER_ATTACK,near);continue;
  }
  if(localOrder(d,near,''')
Path('close.js').write_text(concentrate)
Path('mix.js').write_text(focus(concentrate,fast))
Path('salvo.js').write_text(s.replace('"R-Struc-Factory-Upgrade02"','"R-Struc-Factory-Upgrade01"').replace('"R-Wpn-Cannon-Damage05","R-Struc-Research-Upgrade06"','"R-Wpn-Cannon-Damage05","R-Wpn-Cannon-Accuracy01","R-Struc-Research-Upgrade06"').replace('"R-Wpn-Cannon-ROF02","R-Vehicle-Metals05"','"R-Wpn-Cannon-ROF03","R-Vehicle-Metals05"'))
