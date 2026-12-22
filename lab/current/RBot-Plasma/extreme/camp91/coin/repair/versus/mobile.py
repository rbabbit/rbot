from pathlib import Path
s=Path('rox.js').read_text()
old=Path('legacy.js').read_text()
old=old[:old.index('const spoken')]+old[old.index('const motionPolicy'):]
old='\n'.join(l for l in old.splitlines() if 'setTimer(' not in l)
for f in ('produce','maintain'):
 s=s.replace('function '+f+'(){','function '+f+'(){\n if(rocketOverride&&!siege)return columnRox.'+f+'();')
s=s.replace('if(siege){fightCamp','if(rocketOverride&&!siege){sample5(roster.filter(guns),foes.filter(guns));columnRox.fight();return}\n if(siege){fightCamp')
for f,args in [('eventDestroyed','o'),('eventDroidBuilt','d,factory')]:
 sig='function '+f+'('+args+'){'
 assert sig in s
 s=s.replace(sig,sig+'\n columnRox.'+f+'('+args+');')
s+='\n// Isolate the earlier mobile counterattack policy from the siege and cannon state.\nconst columnRox=(()=>{\n'+old+'\nreturn {eventDestroyed,eventDroidBuilt,produce,maintain,fight};})();\n'
Path('mobile.js').write_text(s)
