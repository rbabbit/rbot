from pathlib import Path
s=Path('c.js').read_text().replace('x:south?x:mapWidth-1-x','x:x').replace('army.length>=110||t>=495&&army.length>=65||t>=640','army.length>=84||t>=400&&army.length>=55||t>=600')
s=s.replace('if(!finish&&!threats.length&&gap>','if(!finish&&!threats.length&&gap>').replace('const cost=gap+e.health*.035+', 'const cost=gap+e.health*.075+(fire[e.id]||0)*.72+').replace('if(target&&(threats.length||finish||distance(d,target)<9)){','if(target){\n   fire[target.id]=(fire[target.id]||0)+1;')
s=s.replace('shell(d)?24:58','shell(d)?24:brandCharge?46:72')
s=s.replace('if(d.order===DORDER_PATROL&&Math.abs(d.y-p.y)<9)continue;', 'if(d.order===DORDER_PATROL&&Math.abs(d.y-p.y)<9&&Math.abs(d.x-p.x)<9)continue;')
Path('d.js').write_text(s)
Path('north.js').write_text(s.replace('Math.random()<0.5?"Brandox3":"Classic"','"Brandox3"'))
