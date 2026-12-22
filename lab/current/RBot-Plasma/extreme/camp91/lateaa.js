function drill(){
 for(const l of enumStruct(me,RESEARCH_LAB).filter(structureIdle))pursueResearch(l,"R-Defense-WallTower-DoubleAAgun");
 if(gameTime<1500000||!isStructureAvailable("WallTower-DoubleAAGun",me))return;
 const y=startPositions[me].y>75?84:65;
 let x=6;
 for(const d of enumDroid(me,DROID_CONSTRUCT)){
  if(d.order===DORDER_BUILD)continue;
  while(x<=30&&getObject(x,y))x++;
  if(x<=30)orderDroidBuild(d,DORDER_BUILD,"WallTower-DoubleAAGun",x++,y);
 }
}
setTimer("drill",1000);
