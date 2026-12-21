from pathlib import Path
import hashlib
src=Path('movement-lab/movement-rbot.js').read_bytes()
assert hashlib.sha256(src).hexdigest()=='0814bb736ac8854b477a2d43551575310ad26714f73277472214abe4d0977b8c'
s=src.decode()
def sub(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
sub('function maintain(){',Path('recovery/base.inc').read_text()+'\nfunction maintain(){')
sub(' if(buildRepairs(workers,idle))return;', ''' restore(workers,idle);
 if(!idle.length||buildRepairs(workers,idle))return;''')
sub('function fight(){',Path('recovery/guard.inc').read_text()+'\nfunction fight(){')
sub(' if(rebuildWave(army,enemies))return;', ''' if(intercept(all.filter(d=>guns(d)&&d.canHitGround&&!d.isVTOL&&d.order!==DORDER_RECYCLE),enemies))return;
 if(rebuildWave(army,enemies))return;''')
sub('const opening=[','const opening=["R-Wpn-Flamer01Mk1",')
sub('  for(const id of priority){','''  for(const id of ["R-Wpn-Flamer01Mk1",...priority.slice(0,5),"R-Wpn-Flamer-Damage03","R-Cyborg-Metals02",...priority.slice(5)]){''')
sub(' for(const f of built(FACTORY).filter(structureIdle)){',''' const plants=built(FACTORY);
 const underAttack=gameTime<dangerUntil;
 const maxWorkers=plants.length<3?Math.max(2,plants.length*2):underAttack?6:gameTime<790000?10:4;
 const queued=plants.filter(f=>!structureIdle(f)).map(f=>getDroidProduction(f));
 let engineering=queued.filter(d=>d&&d.droidType===DROID_CONSTRUCT).length;
 const fireScreen=componentAvailable("CyborgFlamer01")&&!componentAvailable("Cyb-Hvywpn-HPV")&&!componentAvailable("Cyb-Hvywpn-Acannon");
 if(fireScreen){
  for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
   if(funds<75||screen>=60||forces.length>=145)break;
   if(buildDroid(f,"Flamer","CyborgLightBody","CyborgLegs",0,0,componentAvailable("Cyb-Wpn-Thermite")?"Cyb-Wpn-Thermite":"CyborgFlamer01")){screen++;funds-=75;}
  }
 }
 for(const f of plants.filter(structureIdle)){''')
sub('if(trucks<(gameTime<790000?10:4)){','if(trucks+engineering<maxWorkers&&engineering<(underAttack||plants.length<3?1:plants.length)){')
sub('{trucks++;funds-=85;}','{engineering++;funds-=85;}')
sub('  if(funds<160||screen','  if(fireScreen||funds<160||screen')
sub('d.body+" "+d.propulsion);','d.body+" "+d.propulsion+" "+(guns(d)?d.weapons[0].id:"truck"));')
Path('recovery/RBot.js').write_text(s)
