from pathlib import Path
import json,re,collections,zipfile
totals=collections.Counter()
wins=0
for i in range(10):
 s=Path('cobra10/%s.log'%i).read_text(errors='replace')
 r=json.JSONDecoder().raw_decode(re.findall('__REPORTextended__(.+)',s)[-1])[0]
 p=r['playerData'][i%2]
 units=re.findall(r'RBUNIT (\d+) (\w+) (\w+)',s)
 counts=collections.Counter((b,m) for t,b,m in units)
 totals.update(counts)
 assert 'exited normally' in s and all(m in ('HalfTrack','CyborgLegs') for b,m in counts)
 wins+=p['usertype']=='winner'
 print(i,p['usertype'],len(units),p['droidsBuilt'],counts['Body5REC','HalfTrack'],next(t for t,b,m in units if b=='Body5REC'),re.findall('RBBASE (\\d+) true',s)[:4])
print(totals,wins)
