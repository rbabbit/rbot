from pathlib import Path
s=Path('baseline.js').read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
s=s[:s.index(' const inRepair=')]+''' const send=rotateLine(ground,enemies,repair,inside);
'''+s[s.index(' const next={},watch={}'):];edit('function fight(){',Path('rotation.inc').read_text(encoding='utf-8-sig')+'\nfunction fight(){')
edit(' if(rebuildWave(army,enemies))return;',' if(regroupSince){shelter(army,enemies);return;}')
edit('function airRisk(){return gameTime-lastAir<180000||campSeen||quiet();}','function airRisk(){return gameTime-lastAir<120000;}')
edit('if(air.length||ground.some(e=>e.type===STRUCTURE&&[VTOL_FACTORY,REARM_PAD].includes(e.stattype)))','if(air.length)')
edit('if(!campSeen||!isStructureAvailable','if(!airRisk()||!isStructureAvailable')
edit('const priority=campSeen||(gameTime>=180000&&gameTime-lastPressure>160000)','const priority=airRisk()')
edit('if(gun&&buildDroid(f,"Line "+gun,"Body5REC"','const body=componentAvailable("Body11ABT")&&gun!=="Cannon1Mk1"?"Body11ABT":"Body5REC";\n  if(gun&&buildDroid(f,"Line "+gun,body')
edit('return priorities[tech];','return doctrine;')
edit('function weapons(){return tech===2?', '''const doctrine=[...opening,"R-Vehicle-Body11","R-Vehicle-Metals03","R-Struc-Factory-Upgrade04","R-Wpn-Cannon-Damage04","R-Struc-Research-Upgrade05","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5","R-Vehicle-Metals04","R-Struc-Power-Upgrade01","R-Wpn-Cannon-Damage05","R-Struc-Research-Upgrade06","R-Wpn-Cannon6TwinAslt","R-Wpn-Cannon-ROF02","R-Cyborg-Hvywpn-Acannon","R-Cyborg-Metals05","R-Vehicle-Metals05","R-Struc-Research-Upgrade07","R-Wpn-Cannon-Damage06","R-Struc-RprFac-Upgrade04","R-Sys-Autorepair-General","R-Struc-Research-Upgrade08","R-Vehicle-Metals07","R-Wpn-Cannon-ROF04","R-Cyborg-Metals07","R-Wpn-Cannon-Damage09","R-Vehicle-Metals09","R-Cyborg-Metals09",...researchPlan,...priorities[1]];
function weapons(){return true?''')
Path('candidate.js').write_text(s)
s=s[:s.index('// Rebuild a wave')]+'let mustering=false;\n'+s[s.index('// One allocation ledger'):]
s=s[:s.index('function weapons()')]+'function weapons(){return ["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon4AUTOMk1","Cannon1Mk1"];}\n'+s[s.index('function produce()'):]
Path('candidate.js').write_text(s)
