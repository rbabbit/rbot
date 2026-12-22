from pathlib import Path
s=Path('lateB.inc').read_text().replace('7,4,1,-3,-6,-9,-12,-15,-18,-21,-24,-27,-30,-33','7,4,1,-3,-7,-11,-15,-19,-23,-27,-31,-35').replace('12,24,15,21,18,27,5,32','11,25,15,21,5,31').replace('for(const x of [9,13,17,21,25])list.push({x,y:rear(21)});','list.push(...blueprint[0]);')
s=s.replace('if(risks.some(e=>distance(e,p)<11)||!structureCanFit(kind,p.x,p.y))continue;', '''if((p.retry||0)>gameTime||risks.some(e=>distance(e,p)<11)||!structureCanFit(kind,p.x,p.y))continue;
  p.retry=gameTime+45000;''').replace('const d=nearest(idle,p);','const d=nearest(idle.filter(u=>droidCanReach(u,p.x,p.y)),p);').replace('if(!droidCanReach(d,p.x,p.y))','if(!d)').replace('idle.splice(idle.indexOf(d),1);return;', '''idle.splice(idle.indexOf(d),1);
   if(kind===castle)for(let k=0;k<2&&idle.length;k++){
    const helper=nearest(idle,p);
    if(orderDroidBuild(helper,DORDER_BUILD,kind,p.x,p.y))idle.splice(idle.indexOf(helper),1);
   }
   return;''')
s=s.replace('pending.length>=2','pending.filter(s=>!risks.some(e=>distance(e,s)<10)).length>=3').replace('if(excess>0)','if(phase===2&&excess>0)').replace('forces.length<46','forces.length<75').replace('workers.length<10','workers.length<13')
s=s.replace('if(stationCount<30&&built(station).length<30)','if(stationCount<30)').replace('else if(castleCount<50&&built(castle).length<50)','else if(castleCount<50)').replace('if(items.length>=limit','if((kind===castle?castleCount+pending.length:kind===station?stationCount+pending.length:items.length)>=limit')
s=s.replace('else if(d.order!==DORDER_MOVE&&depth(d)>29)move(d,{x:9+d.id%19,y:rear(10+d.id%4)});','''else {
   const dest={x:6+d.id%25,y:rear(phase===2?10+d.id%4:-6-d.id%4)};
   if(d.order!==DORDER_MOVE&&distance(d,dest)>5)move(d,dest);
  }''')
s=s.replace('const excess=', 'const excess=').replace('debug("EXT "', 'debug("CREW "+units.filter(d=>d.droidType===DROID_CONSTRUCT).map(d=>[d.x,d.y,d.order].join(",")).join(" "));\n  debug("EXT "')
Path('late.js').write_text(s)
