from pathlib import Path
s=Path('b.js').read_text()
a=Path('/home/punkech/brand78/Assault/RBot.js').read_text()
s+='\n// Contact-led cannon formation adapted from the local Assault build.\nlet lastLine=0,storm=false,checkpoint=0;\n'+a.splitlines()[106]+'\n'+a[a.index('function cannonField'):a.index('\n}',a.index('function cannonField'))+2]+'\n'
s=s.replace('["R-Wpn-Mortar01Lt","R-Wpn-Mortar-Damage03","R-Wpn-Mortar-ROF02",...armourTech,...siegeTech]','armorPath')
s=s.replace('  let count=forces.filter(d=>guns(d)&&d.weapons[0].id==="Cyb-Wpn-Grenade").length;', '''  if(!brandActive){
   brandBuild(forces,funds);
   let screen=forces.filter(d=>d.droidType===DROID_CYBORG).length;
   for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
    if(!componentAvailable("Cyb-Hvywpn-Acannon")||screen>=40||funds<400||forces.length>140)break;
    if(buildDroid(f,"Guard","CyborgHeavyBody","CyborgLegs",0,0,"Cyb-Hvywpn-Acannon")){screen++;funds-=120}
   }
   return;
  }
  let count=forces.filter(d=>guns(d)&&d.weapons[0].id==="Cyb-Wpn-Grenade").length;''')
s=s.replace('if(duel()){brandAdvance(roster,foes);return}', '''if(duel()){
  if(brandActive)brandAdvance(roster,foes);
  else {
   const armour=roster.filter(d=>guns(d)&&d.canHitGround&&!d.isVTOL&&d.order!==DORDER_RECYCLE);
   sample5(armour,enemies);
   cannonField(armour,foes,built(repairBay).length);
  }
  return;
 }''')
s='\n'.join(l for l in s.splitlines() if 'if(!brandActive&&mortar' not in l)
Path('c.js').write_text(s)
Path('line.js').write_text(s.replace('Math.random()<0.5?"Brandox3":"Classic"','"Classic"'))
