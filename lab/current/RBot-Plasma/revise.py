from pathlib import Path
s=Path('test1.js').read_text()
i=s.index(' if(mixed&&!missiles&&isStructureAvailable("Sys-SensoTower01"')
j=s.index(' const here=enumStruct',i)
s=s[:i]+s[j:]
s=s.replace(' const idle=workers.filter',''' const risks=enumRange(18,wallY,30,ENEMIES,true).filter(guns);
 const exposed=workers.filter(d=>risks.some(e=>distance(d,e)<11));
 for(const d of exposed)if(d.order!==DORDER_MOVE)move(d,{x:clamp(d.x,9,27),y:rear(22)});
 const idle=workers.filter(d=>!exposed.includes(d)).filter''')
s=s.replace('if(!isStructureAvailable(kind,me))return;', 'if(!isStructureAvailable(kind,me))return;')
s=s.replace('const plasma=isStructureAvailable(station,me)&&turrets.length<3;', 'const plasma=isStructureAvailable(station,me)&&turrets.length<3;')
s=s.replace('spare()<(plasma?520:260)','spare()<(plasma?370:115)').replace('gameTime+4800','gameTime+3200')
s=s.replace('if(!idle.length||buildRepairs(workers,idle))return;', 'if(!idle.length||buildRepairs(workers,idle))return;')
s=s.replace(' const plants=built(FACTORY);',''' const plants=built(FACTORY);
 if(wallDone&&gameTime>=nextSite&&gameTime>=dangerEnd&&built(repairBay).length===5&&enumStruct(me,fort).length<50&&gameTime%9600<2400)funds-=130;''')
s=s.replace('if(gameTime>340000)','if(gameTime>290000)')
s=s.replace(' const next={},watch={};',' const next={},watch={};')
s=s.replace('if(!isStructureAvailable(repairBay,me)||spare()<100)','if(!isStructureAvailable(repairBay,me)||spare()<100)')
Path('test2.js').write_text(s)
