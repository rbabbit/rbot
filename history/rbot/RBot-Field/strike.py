from pathlib import Path
s=Path('wave.js').read_text()
s=s.replace('// rbot |','// RBot Aggressive |')
s=s.replace('const twin=good.filter(d=>d.weapons[0].id==="Cannon6TwinAslt");','''const heavy=army.filter(d=>d.droidType===DROID_CYBORG&&d.body==="CyborgHeavyBody").length;''')
s=s.replace('if((readyGun>=77&&army.length>=104)||gameTime>1140000||enemies.some(e=>depth(e)<16)&&good.length>68)released=true;', '''if(!released&&((readyGun>=80 && army.length>=106) || (readyGun>=65 && heavy>=15) ||
    gameTime>1080000 || (enemies.some(e=>depth(e)<16)&&good.length>68))){
  released=true;
  debug("RBOT PUSH "+me+" "+gameTime+" "+readyGun+" "+heavy);
 }''')
s=s.replace('const rush=enemies.some(x=>depth(x)<17);','''const rush=enemies.some(x=>depth(x)<17);
 // Keep the unengaged wing advancing rather than bunching at the closest contact.
 const lead=Math.min(span+3, Math.max(40,tip+10));''')
s=s.replace('const pos=tile(attack+(borg?4:0),lane);','const pos=tile((released&&gap>16?lead:attack)+(borg?4:0),lane);')
s=s.replace('const pos=tile(depth(near)+2,lane*.3+across(near)*.7);','const pos=tile(depth(near)+(borg?4:2),lane*.55+across(near)*.45);')
s=s.replace('const heavy=["Cyb-Hvywpn-Acannon","Cyb-Hvywpn-HPV","Cyb-Hvywpn-Mcannon"]','const heavy=["Cyb-Hvywpn-Acannon","Cyb-Hvywpn-HPV","Cyb-Hvywpn-Mcannon"]')
s=s.replace('"R-Cyborg-Hvywpn-Acannon","R-Wpn-Cannon-Damage07"','"R-Cyborg-Hvywpn-Acannon","R-Cyborg-Hvywpn-HPV","R-Wpn-Cannon-Damage07"')
Path('strike.js').write_text(s)
