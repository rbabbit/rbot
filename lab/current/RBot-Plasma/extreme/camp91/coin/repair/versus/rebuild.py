from pathlib import Path
s=Path('rox.js').read_text()
old=Path('legacy.js').read_text()
def omit(a,b):
 global old
 old=old[:old.index(a)]+old[old.index(b):]
omit('const spoken','const motionPolicy')
omit('let completed','function weapons')
omit('function record','// RBot Aggressive')
old=old.replace('let fallbacks=0,commands=0,researchOrders=0;','')
old='\n'.join(l for l in old.splitlines() if 'setTimer(' not in l)
assert 'setTimer(' not in old
for f in ('produce','maintain'):
 sig='function '+f+'(){'
 assert s.count(sig)==1
 s=s.replace(sig,sig+'\n if(rocketOverride&&!siege)return columnRox.'+f+'();')
s=s.replace('if(siege){fightCamp','''// The siege response still takes priority if a defensive line or heavy AA appears.
 if(rocketOverride&&!siege){
  sample5(roster.filter(guns),foes.filter(guns));
  columnRox.fight();
  return;
 }
 if(siege){fightCamp''')
s=s.replace('function eventDestroyed(o){','function eventDestroyed(o){\n columnRox.eventDestroyed(o);')
s+='''\n// The earlier anti-rocket column manages its own formation, repairs and research.
// It shares the outer timers, production telemetry and chat. Keep separate movement state.
const columnRox=(()=>{\n'''+old+'\nreturn {eventDestroyed,produce,maintain,fight};})();\n'
Path('counter.js').write_text(s)
