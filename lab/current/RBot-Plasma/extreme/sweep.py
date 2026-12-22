from pathlib import Path
s=Path('deep.js').read_text()
a=s.index('  if(cleared&&!targets.length')
b=s.index('  if(wing[d.id]===2',a)
s=s[:a]+'''  // After the first run, sweep the surviving structures. Each group covers a sector.
  if(strikeAt&&gameTime-strikeAt>30000){
   if(targets.length){
    const remaining=targets.filter(o=>[FACTORY,CYBORG_FACTORY,VTOL_FACTORY,POWER_GEN,RESEARCH_LAB].includes(o.stattype));
    const group=remaining.length?remaining:targets;
    const aim=group[Math.floor(d.id/2)%group.length];
    if(!wing[d.id]||wing[d.id]===2||gameTime-wing[d.id]>13000){
     if(orderDroidLoc(d,DORDER_PATROL,aim.x,aim.y)){
      if(!wing[d.id]||wing[d.id]===2)debug("SWEEP "+gameTime+" "+aim.x+" "+aim.y);
      wing[d.id]=gameTime;
     }
    }
    continue;
   }
   if(cleared&&tanks.length){
    if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,nearest(tanks,d));
    continue;
   }
   if(d.order!==DORDER_MOVE)orderDroidLoc(d,DORDER_MOVE,6+d.id%24,fromEdge(20+d.id%3));
   continue;
  }
'''+s[b:]
s=s.replace('if(strikeAt)for(const d of armed)','if(strikeAt&&gameTime-strikeAt<=30000)for(const d of armed)')
Path('sweep.js').write_text(s)
