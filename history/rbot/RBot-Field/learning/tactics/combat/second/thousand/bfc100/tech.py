from pathlib import Path
import re,json
s=Path('reinforce.js').read_text()
def labs(name,t):
 a=s.replace('const topics=[','const topics='+json.dumps(t)+'.concat([').replace('].concat(goals)',']).concat(goals)')
 a+='\nfunction eventResearched(t,l,p){if(p===me)debug("TECH "+gameTime+" "+t.id);}\n'
 Path(name+'.js').write_text(a)
early=['R-Wpn-Cannon5','R-Struc-Research-Upgrade06','R-Vehicle-Body05','R-Vehicle-Prop-Halftracks','R-Defense-HardcreteGate','R-Defense-WallTower02','R-Vehicle-Metals03','R-Struc-Factory-Upgrade04','R-Struc-RepairFacility']
labs('economy',early+['R-Struc-Power-Upgrade01','R-Struc-Factory-Upgrade07','R-Wpn-Cannon6TwinAslt','R-Wpn-Cannon-Damage06','R-Wpn-Cannon-ROF03','R-Wpn-Cannon-Accuracy02','R-Vehicle-Metals05'])
labs('rate',early+['R-Wpn-Cannon6TwinAslt','R-Wpn-Cannon-Damage07','R-Wpn-Cannon-ROF04','R-Wpn-Cannon-Accuracy02','R-Struc-Power-Upgrade01','R-Vehicle-Metals05'])
labs('shield',early+['R-Vehicle-Metals06','R-Wpn-Cannon6TwinAslt','R-Wpn-Cannon-Damage06','R-Wpn-Cannon-ROF03','R-Wpn-Cannon-Accuracy02','R-Struc-Power-Upgrade01'])
