from pathlib import Path
s=Path("stock.js").read_text()
# Delay counterattack until the line has been converted to high velocity cannons.
p=s.replace('if(!breakout&&army.length', 'if(!breakout&&army.length').replace('long.length>=14','long.length>=65').replace('if(breakout||released)return false;', '''if(breakout||released)return false;
 if(!thermalSeen && gameTime>=nextRotate && army.length>=115 && spare()>550 && componentAvailable("Cannon4AUTOMk1")){
   let old=army.filter(d=>d.weapons[0].id==="Cannon1Mk1"&&d.health>70);
   for(const d of old.slice(0,5))orderDroid(d,DORDER_RECYCLE);
   nextRotate=gameTime+10000;
 }
 if(!thermalSeen && gameTime>=900000 && army.length>85){released=true;return false;}''').replace('const gun=weapons().find','const gun=mortarContact&&!thermalSeen&&componentAvailable("Cannon4AUTOMk1")?"Cannon4AUTOMk1":weapons().find')
Path("reserve.js").write_text(p)
# Fast pressure with a broad line, independent movement for rifles already in range.
attack="""
let column=false;
function press(army,foes){
 if(!column&&army.length>=THRESHOLD){column=true;released=true;debug('MARCH '+gameTime);}
 if(!column)return false;
 const units=foes.filter(e=>e.type===DROID&&guns(e));
 const facilities=foes.filter(e=>e.type===STRUCTURE&&[FACTORY,CYBORG_FACTORY,POWER_GEN].includes(e.stattype));
 const plenty=army.length>48;
 for(const d of army){
  let lane=(Math.floor(d.id/2)%25)-12;
  let e=nearest(units,d), f=nearest(facilities,d);
  const gap=e?distance(d,e):100;
  const r=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  if(e&&gap<r-.3){orderDroidObj(d,DORDER_ATTACK,e);continue;}
  if(f&&distance(d,f)<r){orderDroidObj(d,DORDER_ATTACK,f);continue;}
  if(e&&gap<13){move(d,tile(depth(e)+2,across(e)*.6+.4*lane));continue;}
  if(depth(d)>span-19&&foes.length){orderDroidObj(d,DORDER_ATTACK,f||nearest(foes,d));continue;}
  if(depth(d)>span-9){move(d,tile(span-((Math.floor(gameTime/9000)+d.id)%4)*5,lane));continue;}
  move(d,tile(Math.min(depth(d)+16,span),lane));
 }
 return true;
}
"""
rapid=s.replace('function fight(){',attack+'\nfunction fight(){').replace(' const ground=enemies.filter',' if(press(army,foes))return;\n const ground=enemies.filter').replace('screen>=(chosen?[10,38,78][mix]:17)','screen>=68').replace('if(chosen&&lineCount','if(false&&lineCount').replace(' const here=enumStruct',' if(!thermalSeen)return;\n const here=enumStruct').replace(' const topics=goals.concat',' const topics=["R-Wpn-Cannon-Damage02","R-Cyborg-Metals02","R-Vehicle-Body05","R-Struc-Factory-Upgrade02","R-Vehicle-Metals02"].concat(goals).concat')
Path("press.js").write_text(rapid.replace('THRESHOLD','32'))
