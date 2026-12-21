from pathlib import Path
import json,zipfile
s=Path('field.js').read_text().replace('RBot Field','RBot Aggressive')
anchor=' if(quiet()&&(campSeen||scouted)'
assert s.count(anchor)==1
s=s.replace(anchor,''' // Commit a formed cannon group when the gate approaches are clear.
 // A visible air force still requires its escort before the advance.
 if(!released&&line.length>=78&&(!campSeen||aa.length>=5)){
  let left=0,right=0;
  for(const d of line){
   if(d.weapons[0].id!==sniper||d.health<75||d.order===DORDER_RTR)continue;
   if(d.x<18)left++;else right++;
  }
  const breach=enemies.some(e=>(e.y-wallY)*uy<7);
  if(left>=10&&right>=10&&left+right>=30&&!breach)released=true;
 }
'''+anchor)
Path('aggressive.js').write_text(s)
Path('rbot-controller.inc').write_text('R"RB47('+s+')RB47"\n')
with zipfile.ZipFile('RBot-Aggressive.wz','w',zipfile.ZIP_DEFLATED) as z:
 z.write('aggressive.js','multiplay/skirmish/aggressive.js')
 z.writestr('multiplay/skirmish/aggressive.json',json.dumps({'AI':{'js':'aggressive.js','name':'RBot Aggressive','tip':'Early two-gate cannon offensive on RO 1v1 Full FIX'}}))
