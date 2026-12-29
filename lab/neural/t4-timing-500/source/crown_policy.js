
// T3 Cannon. The research scheduler expands prerequisites in the native engine.
// Hold one continuous lab path to Needle after HPV, without starving field upgrades.
const rail=["R-Wpn-RailGun01","R-Wpn-Rail-Damage01","R-Wpn-Rail-Damage02","R-Wpn-RailGun02",
 "R-Cyborg-Hvywpn-RailGunner","R-Wpn-Rail-ROF01","R-Wpn-Rail-Accuracy01","R-Wpn-RailGun03",
 "R-Wpn-Rail-Damage03","R-Wpn-Rail-ROF02","R-Wpn-Rail-ROF03"];
const foundry=["R-Struc-RepairFacility","R-Defense-HardcreteGate","R-Defense-HardcreteWall",
 "R-Defense-WallTower02","R-Vehicle-Body05","R-Vehicle-Prop-Halftracks","R-Wpn-Cannon1Mk1",
 "R-Struc-Research-Upgrade02","R-Wpn-Cannon4AMk1","R-Struc-Factory-Upgrade01","R-Cyborg-Metals01"];
const refine=["R-Wpn-Cannon-Damage05","R-Wpn-Cannon-ROF02","R-Cyborg-Hvywpn-HPV",
 "R-Vehicle-Metals04","R-Cyborg-Metals03","R-Struc-Research-Upgrade04","R-Wpn-Cannon-Accuracy02",
 "R-Wpn-Cannon-Damage07","R-Struc-Research-Upgrade07","R-Wpn-Cannon6TwinAslt","R-Cyborg-Hvywpn-Acannon"];
const doctrine=[["R-Wpn-Cannon-Damage07","R-Wpn-Cannon-Accuracy02"],
 ["R-Wpn-Cannon3Mk1","R-Wpn-PlasmaCannon"],["R-Wpn-Cannon6TwinAslt","R-Cyborg-Hvywpn-Acannon"]];
const advance=["R-Sys-Autorepair-General","R-Struc-Research-Upgrade09","R-Struc-Power-Upgrade01c",
 "R-Struc-Factory-Upgrade07","R-Vehicle-Metals06","R-Cyborg-Metals06","R-Wpn-Cannon-Damage09",
 "R-Vehicle-Body09","R-Vehicle-Prop-Tracks","R-Vehicle-Engine03","R-Defense-WallUpgrade04",
 "R-Wpn-PlasmaCannon","R-Vehicle-Body10","R-Vehicle-Body12","R-Vehicle-Body13","R-Vehicle-Body14",
 "R-Vehicle-Metals09","R-Cyborg-Metals09","R-Struc-Factory-Upgrade09","R-Struc-Power-Upgrade03a",
 "R-Struc-VTOLFactory","R-Struc-VTOLPad","R-Vehicle-Prop-VTOL","R-Wpn-Bomb02","R-Wpn-Bomb05"];
const anti=["RailGun3Mk1","RailGun2Mk1","RailGun1Mk1"];
const burst=["Cannon6TwinAslt","Cannon5VulcanMk1"];
const siege=["Laser4-PlasmaCannon","Cannon375mmMk1"];
const medium=["Cannon4AUTOMk1","Cannon2A-TMk1","Cannon1Mk1"];
const superBorg=["Cyb-Hvywpn-RailGunner","Cyb-Wpn-Rail1","Cyb-Hvywpn-HPV","Cyb-Hvywpn-Acannon",
 "Cyb-Hvywpn-Mcannon","CyborgCannon","CyborgChaingun"];
const available=w=>componentAvailable(undefined,w);
function weapons(specialist=false){
 const order=tech===2||g2High===2?[...burst,...medium.slice(0,1)]:[medium[0],...burst];
 return [...(specialist&&g2High===1?siege:[]),...anti,...order,...siege,...medium.slice(1)];
}
function produce(){
 let funds=spare();
 const labs=built(RESEARCH_LAB).sort((a,b)=>a.id-b.id);
 const done=k=>getResearch(k,me).done;
 const hpv=done("R-Wpn-Cannon4AMk1");
 const strong=hpv&&done("R-Wpn-Cannon-Damage05");
 const extra=campSeen||airCount?["R-Wpn-AAGun01","R-Defense-AASite-QuadBof"]:[];
 const goals=[...foundry,...extra,...(chosen?priorities[tech].slice(0,6):opening),
    ...refine.slice(0,7),...(strong?doctrine[g2High]:[]),...refine.slice(7),...rail,
    ...researchPlan,...advance,...cannonSupport,...Object.keys(cannonTree)];
 for(const lab of labs){
  if(funds<80)break;
  if(!structureIdle(lab))continue;
  const queue=hpv&&lab.id===labs[0].id?[...rail,...goals]:goals;
  for(const k of new Set(queue)){
   if(!done(k)&&g2study(lab,k)){funds-=85;break;}
  }
 }
 if(!crew.released)return;
 const forces=enumDroid(me), roster=forces.filter(guns);
 let screen=forces.filter(d=>d.droidType===DROID_CYBORG).length;
 let escort=forces.filter(isFlak).length;
 const need=airRisk()?Math.min(24,(campSeen?10:5)+airCount):0;
 let lineCount=roster.filter(d=>d.droidType===DROID_WEAPON).length;
 const factories=built(FACTORY);
 let repairer=!built(repairBay).length&&!enumDroid(me,DROID_REPAIR).length&&roster.filter(d=>d.health<55).length>1;
 let sensor=attackedByArtillery>0&&!enumDroid(me,DROID_SENSOR).length;
 for(const f of factories){
  if(funds<90)break;
  if(!structureIdle(f)||crew.queued.has(f.id))continue;
  if(repairer&&available("LightRepair1")&&g2make(f,"Repair",templateBody.VLIGHT,templateProp.LIGHT,0,0,["HeavyRepair","LightRepair1"])){
   repairer=false;funds-=120;continue;
  }
  if(sensor&&available("SensorTurret1Mk1")&&g2make(f,"Sensor",templateBody.LIGHT,templateProp.LIGHT,0,0,"SensorTurret1Mk1")){
   sensor=false;funds-=120;continue;
  }
  const body=available("Body5REC")&&f.modules>=1?"Body5REC":"Body1REC";
  const drive=available("HalfTrack")?"HalfTrack":"wheeled01";
  if(escort<need&&available(flak)&&g2make(f,flak,body,drive,0,0,flak)){
   escort++;funds-=220;continue;
  }
  if(chosen&&lineCount>=[125,95,58][mix]&&screen<[10,38,78][mix]&&built(CYBORG_FACTORY).length&&superBorg.some(available))continue;
  const specialist=f.id===factories[0].id&&lineCount>30;
  const gun=weapons(specialist).find(available);
  if(!gun||(gun==="Cannon1Mk1"&&forces.length>=(airRisk()?122:135)))continue;
  const heavy=f.modules>=2&&(siege.includes(gun)||anti.includes(gun)||attackedByArtillery>50);
  const chassis=heavy?(["Body14SUP","Body13SUP","Body12SUP","Body10MBT","Body9REC"].find(available)||body):body;
  const prop=heavy&&specialist&&available("tracked01")?"tracked01":drive;
  if(g2make(f,gun,chassis,prop,0,0,gun)){
   funds-=230;lineCount++;
   g2emit("DESIGN",[gameTime,g2High,f.id,gun,chassis,prop,specialist]);
  }
 }
 for(const f of built(CYBORG_FACTORY)){
  if(funds<160||screen>=(chosen?[10,38,78][mix]:17)||forces.length>140)break;
  if(!structureIdle(f))continue;
  const w=superBorg.find(available);
  if(w&&g2make(f,w,w.includes("Hvywpn")?"CyborgHeavyBody":"CyborgLightBody","CyborgLegs",0,0,w)){funds-=120;screen++;}
 }
 if(funds>600&&built(REARM_PAD).length)for(const f of built(VTOL_FACTORY).filter(structureIdle))monoFactory3(f);
}
