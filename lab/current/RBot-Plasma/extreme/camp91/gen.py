from pathlib import Path
s=Path('baseline.js').read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
sub('function eventDestroyed(o){','''function eventDestroyed(o){
 sightings.delete(o.id);
 if(o.player===me&&o.type===DROID&&o.isVTOL)aircraftLosses.push(gameTime);''')
sub('[...goals,...normal]','[...(siege?siegeTech:[]),...goals,...normal]')
sub('const forces=enumDroid(me);if(phase)','const forces=enumDroid(me);if(siege){groundBuild(forces,funds);return}if(phase)')
sub('if(old.length&&idle.length)','if(old.length>1&&idle.length)')
sub(' if(phase){\n  defendSky',' if(siege){defendSky(idle);return}\n if(phase){\n  defendSky')
sub(' if(!phase&&launched',''' watchCamp(unitsHere,contacts);
 if(siege){fightCamp(unitsHere,foes);return}
 if(probe){const i=roster.findIndex(d=>d.id===probe);if(i>=0)roster.splice(i,1)}
 if(!phase&&launched''')
sub('restore(workers,idle);','if(siege)reclaimGround(idle);\n restore(workers,idle);')
sub('if(built(airPlant).length<5)develop(idle,airPlant,5','if(built(airPlant).length<4)develop(idle,airPlant,4')
sub('fallbackLine(unitsHere,foes)','fallbackLine(unitsHere.filter(d=>d.id!==probe),foes)')
Path('candidate.js').write_text(s+'\n'+Path('siege.inc').read_text())
