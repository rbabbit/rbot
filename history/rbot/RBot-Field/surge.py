from pathlib import Path
s=Path('strike.js').read_text()
a=s.index('const researchPlan=')
b=s.index('let completed=',a)
s=s[:a]+'''const researchPlan=[
 "R-Defense-HardcreteGate","R-Defense-WallTower02","R-Struc-Research-Upgrade04","R-Struc-Factory-Upgrade01",
 "R-Wpn-Cannon-Damage04","R-Cyborg-Metals01","R-Vehicle-Body11","R-Defense-WallUpgrade03","R-Wpn-Cannon-Accuracy01",
 "R-Vehicle-Prop-Hover","R-Struc-Power-Upgrade01","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5",
 "R-Struc-Research-Upgrade06","R-Vehicle-Engine03","R-Struc-Factory-Upgrade04","R-Vehicle-Metals03",
 "R-Wpn-Cannon6TwinAslt","R-Wpn-Cannon-ROF03","R-Wpn-Cannon-Damage06","R-Wpn-Cannon-Accuracy02",
 "R-Cyborg-Metals03","R-Vehicle-Metals04","R-Sys-Sensor-Upgrade01","R-Cyborg-Hvywpn-Acannon",
 "R-Wpn-Cannon-Damage07","R-Struc-Power-Upgrade01c","R-Vehicle-Metals06","R-Struc-Factory-Upgrade07",
 "R-Wpn-Cannon-ROF05","R-Wpn-Cannon-Damage09","R-Cyborg-Metals06","R-Wpn-Cannon-ROF06"];
''' +s[b:]
s=s.replace('componentAvailable("CyborgHeavyBody")?28:17','componentAvailable("CyborgHeavyBody")?22:10')
s=s.replace('all.length-pending>=122','all.length-pending>=128').replace('old.slice(0,5)','old.slice(0,4)').replace('nextRotate=gameTime+8500;return;', 'nextRotate=gameTime+10500;')
s=s.replace('const heavy=army.filter(d=>d.droidType===DROID_CYBORG&&d.body==="CyborgHeavyBody").length;', 'const twin=good.filter(d=>d.weapons[0].id==="Cannon6TwinAslt").length;')
s=s.replace('(readyGun>=80 && army.length>=106) || (readyGun>=65 && heavy>=15)','(readyGun>=82 && twin>=32 && army.length>=111)').replace('gameTime>1080000','gameTime>1210000').replace('+" "+heavy);','+" "+twin);')
s=s.replace('lane*.55+across(near)*.45','lane*.3+across(near)*.7')
s=s.replace('const pos=tile((released&&gap>16?lead:attack)+(borg?4:0),lane);','const pos=tile(attack+(borg?2:0),lane);')
s=s.replace(' // Keep the unengaged wing advancing rather than bunching at the closest contact.\n const lead=Math.min(span+3, Math.max(40,tip+10));\n','')
Path('surge.js').write_text(s)
