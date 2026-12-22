import json
from pathlib import Path
b=json.loads(Path("brand.js").read_text().splitlines()[0].split("bp=")[1].strip().strip(";"))
s=Path('base.js').read_text()
def sub(a,v):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,v)
sub('watchCamp(unitsHere,contacts);','watchCamp(unitsHere,contacts);\n if(siege)brandActive=false;else chooseCannon(foes);')
sub('decide(roster.filter(guns),enemies,planes);','decide(roster.filter(guns),enemies,planes);\n if(brandActive){brandAdvance(roster,foes);return}')
sub('...(siege?siegeTech:[])','...(siege?siegeTech:brandActive?brandTech:[])')
sub('if(phase){lateProduction','if(brandActive){brandBuild(forces,funds);return}if(phase){lateProduction')
sub('if(siege){defendSky(idle);return}', 'if(siege||brandActive){defendSky(idle);return}')
sub('depth(s)>span*.34','depth(s)>span*(cannonChoice ? .5 : .34)')
s+='\n// Recorded game 78. Samples in 10 second intervals from the south spawn.\n'
for name,k in [('brandRoute','route'),('brandCrew','med'),('brandTech','tech')]:
 v=b[k]
 if k=='tech':v=v[:5]+['R-Sys-MobileRepairTurret01']+v[5:]
 s+='const '+name+'='+json.dumps(v,separators=(',',':'))+';\n'
Path('mix.js').write_text(s+Path('choice.inc').read_text())
