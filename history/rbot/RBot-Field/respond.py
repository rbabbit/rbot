from pathlib import Path
s=Path('guard.js').read_text().replace('let breached=false;',Path('raidresponse.txt').read_text()+'\nlet breached=false;').replace(' if(!army.length)return;',' if(!released)counterRaid(army,enemies,foes);\n if(!army.length)return;').replace('if(!released&&assignGuard','if(!released&&gameTime<1080000&&assignGuard')
s=s.replace('const target=nearest(pursuing?deep:intruders,d);','''const target=nearest(pursuing?deep:intruders,d);
  if(target&&distance(d,target)<4&&front(d)>-16){
   move(d,{x:clamp(d.x+(d.x<target.x?-3:3),4,32),y:d.y-3*Math.sign(uy)});continue;
  }''')
s=s.replace('return local.length===army.length;', 'return true;')
Path('respond.js').write_text(s)
