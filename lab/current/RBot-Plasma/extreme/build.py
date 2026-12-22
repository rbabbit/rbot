from pathlib import Path
import sys
s=Path('../test3.js').read_text()
def change(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
change('turrets.length<3','stationCount<30&&turrets.length<30')
change('enumStruct(me,station).length<3','stationCount<30')
change('const kind=plasma?station:fort;', 'if(plasma){develop(idle,station,30,370,[]);return}\n const kind=fort;')
change('function maintain(){',Path('late.js').read_text()+'\nfunction maintain(){')
change('const need=airRisk()?Math.min(24,(campSeen?10:5)+airCount):0;', 'const need=0;')
change('for(const id of [...goals,...normal])','''if(airRisk()||quiet())goals.unshift("R-Defense-AASite-QuadBof");
  if(getResearch("R-Wpn-PlasmaCannon",me).done)goals.push("R-Defense-Super-Cannon","R-Struc-VTOLFactory","R-Struc-VTOLPad","R-Wpn-Bomb05","R-Struc-Power-Upgrade03");
  for(const id of [...goals,...normal])'''.replace(',"R-Struc-Power-Upgrade03"',''))
change(' const forces=enumDroid(me);',' const forces=enumDroid(me);if(phase){lateProduction(forces,funds);return}')
change('  const list=enumStruct(me,kind);','  if(phase===2&&kind==="A0LightFactory")continue;\n  const list=enumStruct(me,kind);')
change('DORDER_HELPBUILD,DORDER_REPAIR].includes(d.order)','DORDER_HELPBUILD,DORDER_REPAIR,DORDER_DEMOLISH].includes(d.order)')
change(' if(!idle.length||buildRepairs(workers,idle))return;', ''' if(!idle.length||((!phase||built(repairBay).length<2)&&buildRepairs(workers,idle)))return;
 if(phase){
  defendSky(idle);
  expansion(idle,risks);
  return;
 }''')
change('readyWave=true;debug','readyWave=true;launched=gameTime;debug')
change('roster=unitsHere.filter(d=>!plasmaUnit(d))','roster=unitsHere.filter(d=>!d.isVTOL&&!plasmaUnit(d))')
change(' plasmaFight(unitsHere.filter(plasmaUnit),foes);',''' if(planes.length){lastAir=gameTime;airCount=planes.length}
 if(!phase&&launched&&gameTime-launched>=45000)phase=1;
 airPlan(unitsHere,foes);
 if(phase){fallbackLine(unitsHere,foes);return}
 plasmaFight(unitsHere.filter(plasmaUnit),foes);''')
change('setTimer("produce",800);','debug("LIMITS "+[castle,station,airPlant,pad].map(k=>getStructureLimit(k,me)).join(" ")+" "+getDroidLimit(me));\nsetTimer("produce",800);')
Path(sys.argv[1]+'.js').write_text(s)
