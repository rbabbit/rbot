from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parent
digest='a1b49b6c4ad3f3db215ccca44780be4604ddd29b6415d960551162344030d6d1'
def protect():
 for f in ['protected.js','../recovery/switch/Reserve.js','../recovery/reserveMG/rbot.js','../recovery/reserve25/rbot.js']:
  assert hashlib.sha256((root/f).read_bytes()).hexdigest()==digest
def build(table,train=False,phase=0):
 protect()
 s=(root/'protected.js').read_text()
 def replace(a,b):
  nonlocal s
  assert s.count(a)==1,a
  s=s.replace(a,b)
 code=(root/'tactics.inc').read_text().replace('POLICY_DATA',json.dumps(dict(table=table,train=train,phase=phase),sort_keys=True))
 replace('function fight(){',code+'\nfunction fight(){')
 replace(' const ground=roster.filter(eligible);',''' const ground=roster.filter(eligible);
 sample5(ground,enemies);''')
 replace(' if(rebuildWave(army,enemies))return;', ''' launch5(army,enemies);
 if(rebuildWave(army,enemies))return;''')
 replace(' const count=Math.ceil(local.length*(intruders.length ? .85 : .68));',''' const concentrate=local.length>=12&&near.length>=4&&choose5("allocation",near.length>local.length?"outnumbered":"supported");
 const count=Math.ceil(local.length*(intruders.length ? .85 : concentrate ? .78 : .68));
 if(local.length>=12&&near.length>=4&&!intruders.length)mark5("allocation",count);''')
 replace('const raidSize=Math.min','let raidSize=Math.min')
 replace('   sortie=tanks.sort','''   if(choose5("allocation",pressure.length>army.length?"outnumbered":"supported"))
    raidSize=Math.max(gateColumns.length,Math.floor(raidSize*.75));
   mark5("allocation",raidSize);
   sortie=tanks.sort''')
 replace(' const injured=ground.filter(d=>!inRepair(d)&&d.health<(rush?20:34)',''' const candidates=ground.filter(d=>!inRepair(d)&&d.health>=(rush?20:34)&&d.health<(rush?26:42)
    &&!(winning&&forward(d))&&(!pushing||!forward(d)));
  const early=candidates.length>0&&choose5("retreat",pushing?"push":"home");
  if(candidates.length)mark5("retreat",Math.min(cap-busy,candidates.length));
  const injured=ground.filter(d=>!inRepair(d)&&d.health<(early?(rush?26:42):(rush?20:34))''')
 replace('   next[d.id]=prev||d.health;return false;\n  }\n  if(fixed', '''   if(selected5.retreat&&selected5.retreat.act&&d.health>=(rush?20:34))debug("REPAIR5 "+gameTime+" "+d.id);
   next[d.id]=prev||d.health;return false;
  }
  if(fixed''')
 replace(' const borgs=focus.filter',''' // In a mild incursion leave the far wing on its current orders.
 if(force.length>=24&&incoming.length&&deep.length<6){
  const split=choose5("defence",deep.length?"inside":"gate");
  const reserve=force.filter(d=>Math.abs(d.x-interceptX)>10&&d.id%3===0);
  if(reserve.length){
   mark5("defence",reserve.length);
   if(split)force=force.filter(d=>!reserve.includes(d));
  }
 }
 const borgs=focus.filter''')
 replace('  if(released&&motionOrder(d,near,gap,range,lane))continue;', '''  // Route a small group via the weaker shoulder while the centre engages.
  if(released&&Math.floor(d.id/2)%6===0&&d.health>=70&&depth(d)<span-24&&gap>range&&motionBands.length===2){
   const weak=motionBands[0]===motionBands[1]?(across(d)<0?-1:1):motionBands[0]<motionBands[1]?-1:1;
   const alternate=choose5("flank","advance");
   const gate=weak*Math.sign(uy)<0?29:7;
   const target=(d.y-wallY)*uy<3?{x:gate,y:wallY+Math.sign(uy)*5}:tile(depth(d)+7,weak*11);
   if(droidCanReach(d,target.x,target.y)){
    mark5("flank",1);
    if(alternate&&orderDroidLoc(d,DORDER_MOVE,target.x,target.y)){
     if(used5.flank===1)debug("FLANK5 "+[gameTime,d.id,target.x,target.y].join(" "));
     continue;
    }
   }
  }
  if(released&&motionOrder(d,near,gap,range,lane))continue;''')
 return s
