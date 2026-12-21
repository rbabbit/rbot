from pathlib import Path
import json,zipfile
source=Path('../multiplay/skirmish/rbot.js').read_text()
assert 'const formation=decide(army,foes);' in source
s=source.replace('// rbot |','// rbot 2 |').replace('const formation=decide(army,foes);','const formation=decide(army,foes);\n const state=readLine(fighters,foes);')
i=s.index('  const weapon=d.weapons[0],target=')
k=s.index('  if(target){',i)
s=s[:i]+"""  // The model controls contact movement. Logistics, emergency retreats and
  // demolition of unopposed structures are handled independently.
  if(stance==="withdraw"&&depth(d)>row+2){
   moveTo(d,point,DORDER_MOVE);continue;
  }
  if(contactOrder(d,state,repair,!safeBase))continue;
  const target=choose(d,range,targets);
"""+s[k:]
i=s.index('setTimer("produce"')
s=s[:i]+Path('inputs.js').read_text()+'\n'+Path('decision.js').read_text()+'\nconst rbForest='+Path('forest.json').read_text()+';\n'+s[i:]
dist=Path('../rbot2')
d=dist/'multiplay/skirmish'
d.mkdir(exist_ok=True,parents=True)
(d/'rbot2.js').write_text(s,encoding='utf-8')
(d/'rbot2.json').write_text(json.dumps({'AI':{'name':'rbot 2','js':'rbot2.js','tip':'High-oil 1v1, RO_1v1Full_FIX. Cannon tanks and cyborgs with replay-trained movement.'}},indent=2))
with zipfile.ZipFile(dist/'rbot2.wz','w',compression=zipfile.ZIP_DEFLATED) as z:
 for ext in ['js','json']:
  f=d/('rbot2.'+ext);z.write(f,f.relative_to(dist).as_posix())
with zipfile.ZipFile(dist/'rbot2.wz') as z:
 assert z.testzip() is None
 assert z.read('multiplay/skirmish/rbot2.js')==(d/'rbot2.js').read_bytes()
