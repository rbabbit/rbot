from pathlib import Path
s=Path('isolated.js').read_text().replace('armed.length>=100','armed.length>=5').replace('count>=100','count>=5').replace('progressAt=gameTime+30000;', '''progressAt=gameTime+30000;
  if(fleet.length)debug("OBS "+[goal.x,goal.y,foes.length,targets.length,fleet[0].x,fleet[0].y,fleet[0].order,fleet[0].weapons[0].armed].join(" "));''')
Path('probe.js').write_text(s)
Path('spread.js').write_text(s.replace('DORDER_MOVE,goal.x,goal.y','DORDER_MOVE,9+d.id%18,goal.y-Math.sign(uy)*(7+d.id%4)'))
