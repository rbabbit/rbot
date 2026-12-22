from pathlib import Path
s=Path('e.js').read_text()
a=s.index('const completedForts=')
b=s.index('function plasmaFight',a)
s=s[:a]+'''let countFort=0;
function shelterBuild(idle,risks){
 if(countFort<50)develop(idle,fort,50,110,risks);
 else if(stationCount<30)develop(idle,station,30,370,risks);
}
'''+s[b:]
s=s.replace('if(enumStruct(me,castle)', '''if(enumStruct(me,fort).some(e=>e.id===s.id)){countFort++;debug("SITE "+gameTime+" "+s.x+" "+s.y+" "+countFort)}
  if(enumStruct(me,castle)''')
s=s.replace('if(kind===castle){','''if(kind===fort){
  list.push(...fortSites);
  for(const off of [13,11,9,7,5])for(const x of [4,10,13,16,19,22,25,32])list.push({x,y:rear(off)});
 }else if(kind===castle){''').replace('[7,4,1,-3,-7,-11,-15,-19,-23,-27,-31,-35]','[5,2,-2,-5,-8,-11,-14,-17,-20,-23,-26]').replace('[11,25,15,21,5,31]','[5,31,10,26,13,23,16,20]')
s=s.replace('kind===castle?castleCount+','kind===fort?countFort+pending.length:kind===castle?castleCount+')
s=s.replace('if(stationCount<30)develop(idle,station,30,350,risks);','if(countFort<50)develop(idle,fort,50,110,risks);\n  else if(stationCount<30)develop(idle,station,30,350,risks);')
s=s.replace('shelterBuild(idle);','shelterBuild(idle,risks);')
s=s.replace('const risks=enumRange(18,wallY,30,ENEMIES,true).filter(guns);','''const risks=enumRange(18,wallY,60,ENEMIES,true).filter(e=>guns(e)&&!e.isVTOL);''')
s=s.replace('const exposed=workers.filter(d=>risks.some(e=>distance(d,e)<11));','''const exposed=workers.filter(d=>risks.some(e=>distance(d,e)<(phase?14:11))||phase&&d.health<70);''').replace('for(const d of exposed)if(d.order!==DORDER_MOVE)move(d,{x:clamp(d.x,9,27),y:rear(22)});','''for(const d of exposed){
  if(d.health<70&&built(repairBay).length){if(d.order!==DORDER_RTR)orderDroid(d,DORDER_RTR)}
  else if(d.order!==DORDER_MOVE||risks.some(e=>distance(d,e)<12))move(d,{x:d.x<18?7:29,y:rear(13)});
 }''')
s=s.replace('DORDER_REPAIR,DORDER_DEMOLISH','DORDER_RTR,DORDER_REPAIR,DORDER_DEMOLISH')
s=s.replace('const items=enumStruct(me,kind)', '''const safe=kind===castle?18:11;
 const items=enumStruct(me,kind)''').replace('distance(e,s)<10','distance(e,s)<safe').replace('distance(e,p)<11','distance(e,p)<safe')
s=s.replace('if(kind===castle)for(let k=0;k<2','if(kind===castle)for(let k=0;k<1')
s=s.replace('buildDroid(plant,"Engineer","Body1REC"','buildDroid(plant,"Engineer",componentAvailable("Body11ABT")?"Body11ABT":"Body5REC"')
s=s.replace('motionDeath(o);','motionDeath(o);if(o.player===me&&o.droidType===DROID_CONSTRUCT)debug("TL "+gameTime+" "+o.x+" "+o.y+" "+phase+" "+castleCount);')
Path('guard.js').write_text(s)
