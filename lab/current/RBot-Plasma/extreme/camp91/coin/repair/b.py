from pathlib import Path
s=Path('a.js').read_text()
s=s.replace('if(duel()){if(brandActive)brandBuild(forces,funds);else groundBuild(forces,funds);return}', '''if(duel()){
  let count=forces.filter(d=>guns(d)&&d.weapons[0].id==="Cyb-Wpn-Grenade").length;
  if(componentAvailable("Cyb-Wpn-Grenade")&&forces.length<135){
   for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
    if(count>=(brandActive?36:50)||funds<150)break;
    if(buildDroid(f,"Grenadier","CyborgLightBody","CyborgLegs",0,0,"Cyb-Wpn-Grenade")){count++;funds-=80;}
   }
  }
  brandBuild(forces,funds);return
 }''').replace('if(mortar&&support<24','if(!brandActive&&mortar&&support<12').replace('if(funds<120||crews>=10','if(!brandActive||funds<120||crews>=10')
s=s.replace('if(siege||duel()&&!brandActive)','if(siege)').replace('if(brandActive){brandAdvance','if(duel()){brandAdvance')
s=s.replace('const shell=d=>guns(d)&&/^(Mortar|Howitzer)/','const shell=d=>guns(d)&&/^(Mortar|Howitzer|Cyb-Wpn-Grenade)/')
s=s.replace('["R-Wpn-Mortar01Lt","R-Wpn-Mortar3",...brandTech]:siegeTech','["R-Wpn-Mortar01Lt","R-Wpn-Mortar-Damage02",...brandTech]:["R-Wpn-Mortar01Lt","R-Wpn-Mortar-Damage03","R-Wpn-Mortar-ROF02",...armourTech,...siegeTech]')
s=s.replace('army.length>=68||t>=405&&army.length>=48||t>=640','army.length>=110||t>=495&&army.length>=65||t>=640')
s=s.replace('if(r>17.9','if(r>Stats.Weapon[d.weapons[0].fullname].MaxRange/128').replace('shell(d)?40:67','shell(d)?24:58')
s=s.replace('const [,lane,rank]=brandRoute[i],finish=i===brandRoute.length-1;', 'const [,lane,rank]=brandActive?brandRoute[i]:[0,18,36],finish=i===brandRoute.length-1||!brandActive&&brandCharge;')
s=s.replace('const p=point(clamp(lane+d.id%15-7,4,32),line+d.id%5);','const p=point(clamp(lane+d.id%15-7,4,32),line+d.id%5);')
s=s.replace('if(!finish&&!threats.length&&gap>', 'if(!finish&&!threats.length&&gap>')
s=s.replace('if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,target);\n   continue;\n  }\n  const p=point','orderDroidObj(d,DORDER_ATTACK,target);\n   continue;\n  }\n  const p=point')
Path('b.js').write_text(s)
