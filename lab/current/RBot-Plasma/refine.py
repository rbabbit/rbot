from pathlib import Path
s=Path('test2.js').read_text()
s=s.replace('for(const row of [11,9,7,5,3])','for(const row of [12,10,8,6,4])')
s=s.replace('function shelterBuild(idle){','''const completedForts={};
let countFort=0;
function shelterBuild(idle){''')
s=s.replace(' debug("FORT ',''' for(const s of bunkers)if(s.status===BUILT&&!completedForts[s.id]){
  completedForts[s.id]=true;countFort++;debug("SITE "+gameTime+" "+s.x+" "+s.y+" "+countFort);
 }
 debug("FORT ''')
s=s.replace('const sites=plasma?[11,25,18,14,22].map(x=>({x,y:rear(20)})):fortSites;', '''const sites=plasma?[16,20,11,25,14,22].map(x=>({x,y:rear(14)})):fortSites;
 if(!plasma&&countFort>=50&&!bunkers.some(b=>b.status!==BUILT))return;''')
s=s.replace('if(!idle.length||gameTime<nextSite','if((!plasma&&countFort+unfinished.length>=50)||!idle.length||gameTime<nextSite')
s=s.replace('if(orderDroidBuild(d,DORDER_BUILD,kind,p.x,p.y)){','''const loc=pickStructLocation(d,kind,p.x,p.y);
  if(!loc||distance(p,loc)>(plasma?2:0)||gateColumns.includes(loc.x))continue;
  if(orderDroidBuild(d,DORDER_BUILD,kind,loc.x,loc.y)){''')
s=s.replace('if(wallDone&&gameTime>=nextSite&&gameTime>=dangerEnd&&built(repairBay).length===5&&enumStruct(me,fort).length<50&&gameTime%9600<2400)funds-=130;', '''if(wallDone&&built(repairBay).length===5&&gameTime>=nextSite){
  if(isStructureAvailable(station,me)&&enumStruct(me,station).length<3)funds-=365;
  else if(countFort<50&&gameTime%7200<4000)funds-=115;
 }''')
s=s.replace('if(funds<90||!componentAvailable','if(funds<90||!componentAvailable')
s=s.replace('  if(mixed&&missiles&&batterySize', '''  if(!componentAvailable(plasmaGun)&&getResearch("R-Struc-Research-Upgrade06",me).done&&forces.length>=124)continue;
  if(mixed&&missiles&&batterySize''')
s=s.replace('if(d.order===DORDER_ATTACK||d.order===DORDER_MOVE)continue;', 'if(d.order===DORDER_ATTACK||d.order===DORDER_MOVE)continue;')
s=s.replace('y:rear(12+d.id%3)','y:rear(17+d.id%2)')
s=s.replace('const p=nearest(foes,d)||goal;', 'const p=nearest(foes,d)||goal;')
Path('test3.js').write_text(s)
