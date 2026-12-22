from pathlib import Path
for k in ['host','vps_player']:
 s='import banter\n'+Path('saved/'+k+'.py').read_text()
 if k=='host':
  s=s.replace('    def read():','    voice=banter.Session(home) if learner and style=="original-repair" else None\n    def read():').replace('                if learner:learner.feed(line)','                if voice:voice.feed(line)\n                if learner:learner.feed(line)')
 else:
  s=s.replace('        for raw in p.stdout:', '        voice=banter.Session() if learner and learner.style=="original-repair" else None\n        for raw in p.stdout:').replace('            if learner:learner.feed(line)','            if voice:voice.feed(line)\n            if learner:learner.feed(line)')
 assert s.count('voice.feed')==1
 Path(k+'.py').write_text(s)
