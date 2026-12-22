from pathlib import Path
import sys
s=Path('../mix.js').read_text()
def change(x,y):
 global s
 assert s.count(x)==1,x
 s=s.replace(x,y)
change('brandActive?brandTech:[]','duel()?(brandActive?["R-Wpn-Mortar01Lt","R-Wpn-Mortar3",...brandTech]:siegeTech):[]')
change('if(brandActive){brandBuild(forces,funds);return}', 'if(duel()){if(brandActive)brandBuild(forces,funds);else groundBuild(forces,funds);return}')
change('if(siege||brandActive){defendSky','if(siege||duel()){defendSky')
change('if(siege){fightCamp(unitsHere,foes);return}', '''if(siege||duel()&&!brandActive){fightCamp(unitsHere,foes);return}''')
change('function brandBuild(units,funds){','''function duel(){return !!cannonChoice&&!rocketOverride&&!siege}
function brandBuild(units,funds){
 let support=units.filter(shell).length;
 const mortar=["Mortar3ROTARYMk1","Mortar1Mk1"].find(k=>componentAvailable(k));''')
change('  const body=gun!=="Cannon1Mk1"', '''  if(mortar&&support<24&&buildDroid(f,"Patrol support","Body5REC","HalfTrack",0,0,mortar)){support++;funds-=165;continue}
  const body=gun!=="Cannon1Mk1"''')
change('if(brandCharge&&army.length<52&&t<1000)brandCharge=false;', '''const leading=army.filter(d=>!shell(d)&&d.order!==DORDER_RTR).map(depth).sort((a,b)=>b-a);
 const front=leading[Math.floor(leading.length*.25)]||18;
 const fire={};
 if(brandCharge&&army.length<32&&t<640)brandCharge=false;''')
change('army.length>=74||t>=1000','army.length>=68||t>=405&&army.length>=48||t>=640')
change('finish?12:rank):117','finish?12:rank):122')
change('if(d.health<75){','if(d.health<(shell(d)?40:67)){')
change('  let target=null,best=Infinity;\n  for(const e of threats.length?threats:foes){','''  if(shell(d)){
   let best=Infinity,victim;
   for(const e of foes){
    const r=distance(d,e);
    if(r>17.9||r<3)continue;
    const cost=r*.3+e.health*.035+(fire[e.id]||0)*1.2+(guns(e)?0:6);
    if(cost<best){victim=e;best=cost}
   }
   if(victim){fire[victim.id]=(fire[victim.id]||0)+1;orderDroidObj(d,DORDER_ATTACK,victim)}
   else if(d.order!==DORDER_MOVE)move(d,tile(Math.max(16,front-6),d.id%17-8));
   continue;
  }
  let target=null,best=Infinity;
  for(const e of threats.length?threats:foes){''')
change('if(!finish&&!threats.length&&gap>8.8)continue;', 'if(!finish&&!threats.length&&gap>Stats.Weapon[d.weapons[0].fullname].MaxRange/128)continue;')
change('!pushCamp?tile(34+d.id%4','!pushCamp?tile((duel()?16:34)+d.id%4')
change('Math.max(29,front-6)','Math.max(duel()?14:29,front-6)')
Path(sys.argv[1]+'.js').write_text(s)
