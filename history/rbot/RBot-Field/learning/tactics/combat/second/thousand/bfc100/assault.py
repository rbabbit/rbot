from pathlib import Path
s=Path('reserve.js').read_text()
s=s.replace('const topics=goals.concat','''const topics=["R-Wpn-Cannon5","R-Struc-Research-Upgrade03","R-Vehicle-Body05","R-Vehicle-Prop-Halftracks","R-Defense-HardcreteGate","R-Defense-WallTower02","R-Struc-Factory-Upgrade02","R-Vehicle-Metals03","R-Struc-RepairFacility","R-Wpn-Cannon-Damage05","R-Struc-Research-Upgrade06","R-Wpn-Cannon6TwinAslt","R-Wpn-Cannon-ROF02","R-Vehicle-Metals05","R-Wpn-Cannon-Damage07"].concat(goals).concat''')
s=s.replace('mortarContact&&!thermalSeen&&componentAvailable("Cannon4AUTOMk1")?"Cannon4AUTOMk1":weapons().find(w=>componentAvailable(w))','["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon4AUTOMk1","Cannon1Mk1"].find(w=>componentAvailable(w))')
s=s.replace('d.weapons[0].id==="Cannon4AUTOMk1"','/Cannon[56]/.test(d.weapons[0].id)').replace('componentAvailable("Cannon4AUTOMk1")','componentAvailable("Cannon5VulcanMk1")')
s=s.replace('long.length>=65','long.length>=52').replace('if(chosen&&lineCount','if(!mortarContact&&chosen&&lineCount').replace('(airRisk()?122:135)','(thermalSeen?135:83)')
s=s.replace('if((mortarContact||thermalSeen)','if((rocketsSeen||mortarContact||thermalSeen)').replace('if(!W.length||!released||!near','if(rocketsSeen||!W.length||!released||!near')
s=s.replace('if(!W.length&&near&&fallback','if(!rocketsSeen&&!W.length&&near&&fallback').replace('if(!W.length&&posture!==0&&near','if((!W.length||rocketsSeen)&&posture!==0&&near')
Path('assault.js').write_text(s)
