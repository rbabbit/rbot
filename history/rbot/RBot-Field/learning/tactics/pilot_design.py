from pathlib import Path
import json
s=Path('frozen.js').read_text()
def rep(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
def ids(names):
 return ['R-'+n for n in names.split()]
opening=ids('Vehicle-Prop-Halftracks Vehicle-Body05 Cyborg-Metals01 Defense-HardcreteGate Defense-WallTower02 Struc-Research-Upgrade02 Struc-Factory-Upgrade01 Wpn-Cannon4AMk1 Wpn-Cannon-Damage03 Struc-Factory-Upgrade03 Vehicle-Metals02 Cyborg-Metals02 Struc-Research-Upgrade04')
prefix=['Wpn-Cannon-Damage05 Wpn-Cannon-ROF02 Cyborg-Hvywpn-HPV Vehicle-Metals04 Cyborg-Metals03 Wpn-Cannon-Accuracy02','Vehicle-Armor-Heat03 Defense-WallUpgrade04 Wpn-Cannon-Damage04 Cyborg-Armor-Heat02 Cyborg-Hvywpn-HPV Wpn-Cannon-ROF02','Wpn-Cannon5 Wpn-Cannon-Damage05 Wpn-Cannon6TwinAslt Cyborg-Hvywpn-Acannon Wpn-Cannon-ROF02']
rep('const researchPlan=', 'const opening='+json.dumps(opening)+';\nconst researchPlan=')
rep('let completed={};','const priorities='+json.dumps([ids(a) for a in prefix])+'''.map(p=>[...p,...opening,...researchPlan,"R-Vehicle-Armor-Heat04","R-Wpn-Cannon-Damage09"]);
let completed={};''')
rep('...researchPlan]:researchPlan;', '...researchList()]:researchList();')
rep('if(topic&&!topic.done&&pursueResearch(lab,id)){','if(topic&&!topic.done&&pursueResearch(lab,id)){researchOrders++;')
rep('const weaponList=["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon1Mk1"];','function weapons(){return tech===2?["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon4AUTOMk1","Cannon1Mk1"]:["Cannon4AUTOMk1","Cannon6TwinAslt","Cannon5VulcanMk1","Cannon1Mk1"];}')
rep('weaponList.find','weapons().find')
rep('if(gun==="Cannon1Mk1"','if(chosen&&lineCount>=[125,95,58][mix]&&screen<[10,38,78][mix])continue;\n  if(gun==="Cannon1Mk1"')
rep('const gun=weapons()', 'const lineCount=forces.filter(d=>guns(d)&&d.droidType===DROID_WEAPON).length;\n const gun=weapons()')
rep('screen>=(componentAvailable("CyborgHeavyBody")?28:17)','screen>=(chosen?[10,38,78][mix]:17)')
rep(' recon(all,foes,planes);',' decide(all.filter(guns),enemies,planes);\n recon(all,foes,planes);')
rep(' if(!released)counterRaid', ''' if(!released&&chosen&&posture!==0&&army.length>=(posture===1?78:112)&&gameTime>(posture===1?350000:620000)){
  released=true;debug("ADVANCE "+gameTime);
 }
 if(!released)counterRaid''')
rep('if(target&&distance(d,target)<4&&front(d)>-16){','if(target&&front(d)>-16&&fallback(d,distance(d,target),7,target,across(d)))continue;\n  if(!chosen&&target&&distance(d,target)<4&&front(d)>-16){')
rep('if(!released&&!rush&&depth(d)>12&&gap<range-2){','''if(near&&fallback(d,gap,range,near,lane))continue;
  if(posture!==0&&near&&gap<=range-.3){orderDroidObj(d,DORDER_ATTACK,near);continue;}
  if(!chosen&&!released&&!rush&&depth(d)>12&&gap<range-2){''')
rep('const lane=(Math.floor(d.id/2)%15-7)*1.45;', 'const lane=(Math.floor(d.id/2)%15-7)*[1.45,.85,1.8][posture];')
rep('if(released&&near&&gap<14&&gap>6){','if(posture===0&&released&&near&&gap<14&&gap>6){')
rep('const pos=tile((released&&gap>16?lead:attack)+(borg?4:0),lane);','''const pos=tile((released&&gap>16?lead:attack)+(borg?4:0),lane);
  if(released&&posture!==0&&near&&gap<16&&gap>=range){
   move(d,tile(depth(near)-range+2,across(near)*.7+lane*.3));continue;
  }''')
Path('brain.js').write_text(Path('policy.js').read_text()+s)
