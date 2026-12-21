from pathlib import Path
s=Path("assault.js").read_text()
s=s.replace('"R-Struc-Factory-Upgrade02","R-Vehicle-Metals03"','"R-Struc-Factory-Upgrade01","R-Vehicle-Metals03"').replace('"R-Wpn-Cannon-Damage05","R-Struc-Research-Upgrade06","R-Wpn-Cannon6TwinAslt","R-Wpn-Cannon-ROF02"','"R-Struc-Factory-Upgrade04","R-Wpn-Cannon-Damage05","R-Struc-Power-Upgrade01","R-Wpn-Cannon-ROF02","R-Struc-Research-Upgrade06","R-Wpn-Cannon6TwinAslt","R-Wpn-Cannon-Accuracy01"')
s=s.replace('const long=army.filter(d=>/Cannon[56]/.test(d.weapons[0].id));','''// Count combat-ready assault tanks. Do not commit a depleted screen into a fresh salvo.
 const long=army.filter(d=>/Cannon[56]/.test(d.weapons[0].id)&&d.health>65);
 const twins=long.filter(d=>d.weapons[0].id==="Cannon6TwinAslt").length;
 const assembled=thermalSeen||!rocketsSeen||(twins>=32 && long.length>=66);''').replace('if(!breakout&&army.length','if(assembled&&!breakout&&army.length').replace('debug("BREAKOUT "+gameTime+" "+army.length)','debug("BREAKOUT "+gameTime+" "+army.length+" "+long.length+" "+twins)')
s=s.replace('army.length>=115 && spare()>550','army.length>=106 && spare()>900').replace('let old=army.filter(d=>d.weapons[0].id==="Cannon1Mk1"&&d.health>70);','''let old=army.filter(d=>d.weapons[0].id==="Cannon1Mk1"&&d.health>70);
   if(!old.length && componentAvailable("Cannon6TwinAslt"))old=army.filter(d=>d.weapons[0].id==="Cannon4AUTOMk1"&&d.health>70);''').replace('gameTime>=900000 && army.length>85','gameTime>=1130000 && army.length>85')
Path("twin.js").write_text(s)
