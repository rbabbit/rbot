from pathlib import Path
s=Path('wave.js').read_text()
s=s.replace('if(!thermalSeen && gameTime>=900000 && army.length>85){released=true;return false;}','''// Never send a short line out just because the clock hit fifteen minutes.
 if(!thermalSeen && gameTime>=930000 && army.length>=103 && long.length>=43){
  released=true;debug("WAVE "+gameTime+" "+army.length+" "+long.length);return false;
 }
 if(gameTime>1160000&&army.length>=80){released=true;return false;}''')
s=s.replace('army.length>=(net[5]||[96])[0]','army.length>=(rocketsSeen&&!thermalSeen?106:(net[5]||[96])[0])')
s=s.replace('screen>=(chosen?[10,38,78][mix]:17)','screen>=(rocketsSeen&&componentAvailable("Cyb-Hvywpn-Acannon")?40:chosen?[10,38,78][mix]:17)')
s=s.replace('if(!mortarContact&&chosen&&lineCount','if(!rocketsSeen&&!mortarContact&&chosen&&lineCount')
s=s.replace('if(rocketsSeen&&released&&near&&gap<16)','if(rocketsSeen&&released&&near&&gap<16)')
Path('reinforce.js').write_text(s)
Path('armor.js').write_text(s.replace('"R-Wpn-Cannon-Damage05","R-Struc-Research-Upgrade06"','"R-Wpn-Cannon-Damage05","R-Cyborg-Hvywpn-Acannon","R-Struc-Research-Upgrade06"'))
Path('accuracy.js').write_text(s.replace('"R-Wpn-Cannon-Damage05","R-Struc-Research-Upgrade06"','"R-Wpn-Cannon-Damage05","R-Wpn-Cannon-Accuracy02","R-Struc-Research-Upgrade06"'))
