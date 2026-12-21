from pathlib import Path
s=Path('field.js').read_text()
a=s.index('const researchPlan=')
b=s.index('let completed=',a)
s=s[:a]+'''const researchPlan=[
 "R-Cyborg-Metals01","R-Wpn-Cannon-Damage01","R-Struc-Research-Upgrade01","R-Struc-Factory-Upgrade01","R-Vehicle-Metals01",
 "R-Cyborg-Metals02","R-Wpn-Cannon-Damage02","R-Struc-Research-Upgrade02","R-Wpn-Cannon-Accuracy01","R-Wpn-Cannon4AMk1",
 "R-Cyborg-Metals03","R-Wpn-Cannon-Damage03","R-Struc-Research-Upgrade04","R-Cyborg-Metals04","R-Cyborg-Hvywpn-HPV",
 "R-Wpn-Cannon-Damage04","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5","R-Cyborg-Hvywpn-Acannon",
 "R-Vehicle-Metals02","R-Vehicle-Body11","R-Vehicle-Prop-Halftracks","R-Cyborg-Metals05","R-Struc-RepairFacility",
 "R-Defense-HardcreteGate","R-Defense-WallTower02","R-Struc-Factory-Upgrade04","R-Struc-Power-Upgrade01",
 "R-Wpn-Cannon-Damage06","R-Wpn-Cannon-ROF03","R-Struc-Research-Upgrade06","R-Wpn-Cannon6TwinAslt",
 "R-Cyborg-Metals07","R-Vehicle-Metals05","R-Wpn-Cannon-Accuracy02","R-Wpn-Cannon-Damage09","R-Wpn-Cannon-ROF05","R-Cyborg-Metals09"];
''' +s[b:]
s=s.replace('gameTime<790000?10:4','gameTime<240000?4:8').replace('screen>=8||forces.length>140','screen>=72||forces.length>=149').replace('if(funds<90)break;', 'if(funds<(screen<55?420:100))break;').replace('funds<160','funds<75')
s=s.replace('function maintain(){','function maintain(){\n if(gameTime<240000)return;')
s=s.replace(' const best=weaponList',' if(line.length+army.filter(d=>d.droidType===DROID_CYBORG).length>=36)released=true;\n const best=weaponList')
a=s.index(' const attack=released?')
b=s.index(' if(tip>',a)
s=s[:a]+''' const attack=released?Math.min(span+3,Math.max(48,tip+12)):Math.min(36,span*.30);
''' +s[b:]
s=s.replace('if(released&&(d.y-wallY)*uy<2&&gap>5)','if(released&&gameTime>450000&&(d.y-wallY)*uy<2&&gap>5)')
s=s.replace('if(released&&near&&gap<range-.3)','if(released&&near&&gap<range-.3&&(!borg||gap<3))')
s=s.replace('if(released&&near&&gap<14&&gap>6)','if(released&&near&&gap<15&&gap>(borg?3:6))')
s=s.replace('depth(near)+2,lane*.3+across(near)*.7','depth(near)+(borg?4:1),lane*.5+across(near)*.5')
s=s.replace('if(!released&&!rush','if(!released&&!rush')
s=s.replace('// RBot Field','// RBot Aggressive')
Path('push.js').write_text(s)
