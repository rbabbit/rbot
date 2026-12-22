from pathlib import Path
s=Path('first.inc').read_text()
s=s.replace('const plots={},taken={},anchor={};','''const plots={},taken={},anchor={};
let castleCount=0,stationCount=0;
function eventStructureBuilt(s){
 if(s.player!==me||taken[s.id])return;
 taken[s.id]=true;
 if(s.stattype===DEFENSE){
  if(enumStruct(me,castle).some(e=>e.id===s.id)){castleCount++;debug("CASTLE "+gameTime+" "+s.x+" "+s.y+" "+castleCount)}
  if(enumStruct(me,station).some(e=>e.id===s.id)){stationCount++;debug("STATION "+gameTime+" "+s.x+" "+s.y+" "+stationCount)}
 }
}''')
s=s.replace('if(built(station).length<30)develop(idle,station,30,350,risks);','''if(stationCount<30&&built(station).length<30)develop(idle,station,30,350,risks);''')
s=s.replace('else if(built(castle).length<50)develop(idle,castle,50,1000,risks);','''else if(castleCount<50&&built(castle).length<50)develop(idle,castle,50,1000,risks);''')
s=s.replace('const excess=forces.length-aircraft.length-(getDroidLimit(me)-101);','''if(phase===1&&forces.length<46&&funds>1800){
  const factory=built(FACTORY).find(structureIdle);
  if(factory)buildDroid(factory,"Fallback plasma","Body11ABT","HalfTrack",0,0,plasmaGun);
 }
 const excess=forces.length-aircraft.length-(Math.min(150,getDroidLimit(me))-101);''')
s=s.replace('if(!droidCanReach(d,p.x,p.y))continue;', '''if(!droidCanReach(d,p.x,p.y))continue;''')
s=s.replace('if(orderDroidBuild(d,DORDER_BUILD,kind,p.x,p.y)){','''if(orderDroidBuild(d,DORDER_BUILD,kind,p.x,p.y)){
   debug("BUILD6 "+gameTime+" "+kind+" "+p.x+" "+p.y);''')
s=s.replace('if(!idle.length||!isStructureAvailable(kind,me))return;', 'if(!idle.length||!isStructureAvailable(kind,me))return;')
s=s.replace('if(!raid){if(d.order!==DORDER_HOLD)orderDroid(d,DORDER_HOLD);continue}', 'if(!raid){if(d.order!==DORDER_HOLD)orderDroid(d,DORDER_HOLD);continue}')
Path('late.js').write_text(s)
