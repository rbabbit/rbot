from pathlib import Path
s=Path('base.js').read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
sub('function maintain(){',Path('phase.js').read_text()+'\nfunction maintain(){')
sub(' const here=enumStruct(me).filter(s=>s.y===wallY);',''' const here=enumStruct(me).filter(s=>s.y===wallY);
 if(here.filter(s=>s.status===BUILT).length>=28||gameTime>220000)wallDone=true;
 if(enumRange(18,wallY,20,ENEMIES,true).some(guns))dangerEnd=gameTime+45000;
 if(wallDone||dangerEnd>gameTime){
  defendSky(idle);
  if(idle.length)shelterBuild(idle);
  for(const d of idle)if(d.order!==DORDER_MOVE&&(d.y-wallY)*uy>-12)move(d,{x:10+d.id%17,y:rear(18)});
  return;
 }''')
sub('const maxWorkers=plants.length<3?Math.max(2,plants.length*2):underAttack?6:gameTime<790000?10:4;', 'const maxWorkers=underAttack||dangerEnd>gameTime?3:wallDone?6:10;')
sub('if((underAttack||plants.length<5)?trucks+engineering<maxWorkers&&engineering<1:trucks+newEngineers<maxWorkers){','if(trucks+engineering<maxWorkers&&gameTime>=nextTruck){')
sub('engineering++;newEngineers++;','engineering++;newEngineers++;if(wallDone||gameTime>180000)nextTruck=gameTime+30000;')
sub('  for(const id of mixed','  const normal=mixed')
sub(']:priority){',''']:priority;
  const goals=gameTime>65000?["R-Defense-Pillbox05"]:[]; 
  if(gameTime>340000)goals.push("R-Wpn-PlasmaCannon","R-Defense-PlasmaCannon");
  for(const id of [...goals,...normal]){''')
sub(' let batterySize=forces', ' let plasmaCount=forces.filter(plasmaUnit).length+queued.filter(plasmaUnit).length;\n let batterySize=forces')
sub('  if(mixed&&missiles&&batterySize','''  if(componentAvailable(plasmaGun)&&plasmaCount<25){
   if(funds>=400&&buildDroid(f,"Plasma",componentAvailable("Body11ABT")?"Body11ABT":"Body5REC","HalfTrack",0,0,plasmaGun)){funds-=580;plasmaCount++;}
   continue;
  }
  if(mixed&&missiles&&batterySize''')
sub('const roster=enumDroid(me);','const unitsHere=enumDroid(me),roster=unitsHere.filter(d=>!plasmaUnit(d));')
sub(' const enemies=foes.filter(e=>guns(e));',' plasmaFight(unitsHere.filter(plasmaUnit),foes);\n const enemies=foes.filter(e=>guns(e));')
Path('pilot.js').write_text(s)
