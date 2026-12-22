from pathlib import Path
s=Path('d.js').read_text()
s=s[:s.index('  if(!brandActive){\n   brandBuild')]+s[s.index('  let count=forces.filter(d=>guns(d)&&d.weapons[0].id==="Cyb-Wpn-Grenade")'):]
s=s.replace('...brandTech]:armorPath','...brandTech]:["R-Wpn-Mortar01Lt","R-Wpn-Mortar-Damage02",...armorPath]')
s=s.replace('brandActive?36:50','brandActive?36:40')
s=s[:s.index('  if(brandActive)brandAdvance')]+'''  brandAdvance(roster,foes);
'''+s[s.index('  return;\n }\n const repair=built',s.index('  if(brandActive)brandAdvance')):]
s=s[:s.index('// Contact-led cannon')]+s.split('// Contact-led cannon')[1].splitlines()[2]+'\n'
s=s.replace('const [,lane,rank]=brandActive?brandRoute[i]:[0,18,36],finish=i===brandRoute.length-1||!brandActive&&brandCharge;', '''const contact=nearest(foes.filter(guns),home);
 const lane=brandActive?brandRoute[i][1]:contact?clamp(contact.x,12,24):18;
 const rank=brandActive?brandRoute[i][2]:contact?clamp((south?contact.y:mapHeight-1-contact.y)+3,12,105):35;
 const finish=i===brandRoute.length-1||!brandActive&&brandCharge&&(!contact||t>850);''')
s=s.replace('if(distance(d,p)>3)orderDroidLoc(d,brandCharge?', 'if(distance(d,p)>3)orderDroidLoc(d,brandActive&&brandCharge?')
s=s.replace('if(d.order===DORDER_PATROL','if(d.order===DORDER_PATROL')
s=s.replace('if(brandCharge&&army.length<32','if(brandCharge&&army.length<32')
s=s.replace('army.length>=84||t>=400','army.length>=(brandActive?84:103)||t>=(brandActive?400:455)')
Path('e.js').write_text(s)
Path('column.js').write_text(s.replace('Math.random()<0.5?"Brandox3":"Classic"','"Classic"'))
