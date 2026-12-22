from pathlib import Path
s=Path('lateC.inc').read_text().replace('DORDER_MOVE,goal.x,goal.y','DORDER_MOVE,9+d.id%18,goal.y-Math.sign(uy)*(7+d.id%4)').replace('forces.length<75','forces.length<52')
s=s.replace('phase===2?10+d.id%4:-6-d.id%4','phase===2?10+d.id%4:castleCount<14?-6-d.id%4:-Math.min(41,16+Math.floor((castleCount-14)/6)*5)-d.id%4')
s=s.replace('if(built(airPlant).length<5)develop(idle,airPlant,5,100,risks);','''for(const f of built(airPlant)){
   if(!idle.length||f.modules>=2||!isStructureAvailable("A0FacMod1",me))continue;
   const d=nearest(idle,f);
   if(orderDroidBuild(d,DORDER_BUILD,"A0FacMod1",f.x,f.y))idle.splice(idle.indexOf(d),1);
  }
  if(built(airPlant).length<5)develop(idle,airPlant,5,100,risks);''')
s=s.replace('plots[kind]=list;', '''if(kind===pad)for(let y=35;y>=2;y-=2)for(let x=5;x<=31;x+=2)if(!gateColumns.includes(x))list.push({x,y:rear(y)});
 plots[kind]=list;''')
s=s.replace('progressAt=gameTime+30000;', '''progressAt=gameTime+30000;
  if(fleet.length)debug("OBS "+[goal.x,goal.y,foes.length,targets.length,fleet[0].x,fleet[0].y,fleet[0].order,fleet[0].weapons[0].armed].join(" "));''')
Path('late.js').write_text(s)
