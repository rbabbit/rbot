from pathlib import Path
s=Path('../Headless47/rbot3.js').read_text()
def sub(a,b):
 global s
 assert s.count(a)==1
 s=s.replace(a,b)
sub('const researchPlan=[','const researchPlan=["R-Cyborg-Metals01",')
sub('"R-Defense-WallUpgrade03",','"R-Cyborg-Metals02","R-Defense-WallUpgrade03",')
sub('"R-Wpn-Cannon-Damage06",','"R-Cyborg-Metals03","R-Wpn-Cannon-Damage06",')
sub('"R-Vehicle-Metals04",','"R-Vehicle-Metals04","R-Cyborg-Hvywpn-Acannon",')
sub('"R-Wpn-Cannon-ROF05"','"R-Cyborg-Metals06","R-Wpn-Cannon-ROF05"')
sub('screen>=8','screen>=(componentAvailable("CyborgHeavyBody")?28:17)')
sub(' const old=line.filter',' const old=line.filter')
sub('if((good.length>=92&&twin.length>=42)||gameTime>1270000||enemies.some(e=>depth(e)<16)&&good.length>68)released=true;', '''// Form a strike group around upgraded hover cannons. Attack as a wave, not in single file.
 const readyGun=good.filter(d=>d.health>70&&d.propulsion==="hover01").length;
 if((readyGun>=77&&army.length>=104)||gameTime>1140000||enemies.some(e=>depth(e)<16)&&good.length>68)released=true;''')
sub('  if(released&&near&&gap<14&&gap>6){','''  if(released&&near&&gap<14&&gap>6){''')
sub('  if(repair&&d.health<(rush?20:34))','  if(repair&&d.health<(rush?20:34))')
sub('const pos=tile(attack+(borg?2:0),lane);','const pos=tile(attack+(borg?4:0),lane);')
Path('wave.js').write_text(s)
s=s.replace('const gun=weaponList.find(w=>componentAvailable(w));','''const gun=weaponList.find(w=>componentAvailable(w));
 const assaultBody=componentAvailable("Body11ABT")&&componentAvailable("hover01");''')
s=s.replace('gun==="Cannon1Mk1"?"Body1REC"','gun==="Cannon1Mk1"&&!assaultBody?"Body1REC"').replace('gun==="Cannon1Mk1"?"wheeled01"','gun==="Cannon1Mk1"&&!assaultBody?"wheeled01"')
s=s.replace('const readyGun=good.filter','const readyGun=line.filter').replace('readyGun>=77&&army.length>=104','readyGun>=54&&army.length>=105')
s=s.replace('&& !enemies.some','&&d.propulsion!=="hover01"&& !enemies.some').replace('best!=="Cannon1Mk1"&&!released','componentAvailable("Body11ABT")&&componentAvailable("hover01")&&!released')
Path('spear.js').write_text(s)
