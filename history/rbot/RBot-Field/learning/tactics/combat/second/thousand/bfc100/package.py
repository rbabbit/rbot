from pathlib import Path
import sys,json,re,hashlib,zipfile,shutil,csv,collections
from arena import D,S
out=D.parent/'BFC-100'
out.mkdir(exist_ok=True)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(Path('baseline/rbot.js'))==sha(D.parent/'Repair-25/RBot.js')
for f in S.rglob('*.js'):
 if 'bfc_trainer' in str(f):assert sha(f)==sha(D.parent/'Duel3/profile/multiplay/skirmish'/f.relative_to(S))
seen=set()
rows=[]
for d,start in [('baseline',913000),(sys.argv[1],int(sys.argv[2]))]:
 p=Path(d)
 scores=collections.Counter()
 for i in range(100):
  f=p/f'{i}.frames'
  if not f.exists() and 'partial' in sys.argv:continue
  s=(p/f'{i}.log').read_text()
  assert ('Fixture seed '+str(start+i)+'\n') in s and 'Local AI loaded 1' in s
  assert not any(x in s for x in ['ReferenceError:', 'TypeError:', 'SyntaxError:', 'error   |'])
  report=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
  g=report['game']
  assert not g['cheated'] and g['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
  assert [g[k] for k in ['baseType','multiTechLevel','powerType','scavengers','alliancesType','maxPlayers']]==[2,1,2,0,0,2]
  a,b=report['playerData'][::(-1 if i%2 else 1)]
  assert a['position']==i%2 and b['position']==1-i%2
  assert a['ai']['scriptName']=='adaptive.js' and b['ai']['scriptName']=='bfc_trainer.js'
  assert min(a['droidsBuilt'],b['droidsBuilt'])>10
  if g['timeout']:result='timeout'
  else:
   assert sorted([a['usertype'],b['usertype']])==['loser','winner']
   result=a['usertype']
  replay=p/f'{i}.wzrp'
  tag=sha(replay)
  assert tag not in seen and replay.stat().st_size>10000
  seen.add(tag)
  scores[(i%2,result)]+=1
  units=re.findall('^RBUNIT (.+)',s,re.M)
  assert not any('wheeled' in u.lower() for u in units)
  rows.append([d,i,start+i,['North','South'][i%2],result,report['gameTime']//1000,a['kills'],b['kills'],a['droidsBuilt'],b['droidsBuilt'],s.count('\nHEALED '),s.count('\nREFIRE '),a['researchComplete'],sha(p/'rbot.js'),tag])
 print(d,scores)
if 'partial' in sys.argv:quit()
with (out/'results.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('build game seed side result seconds kills BFCkills produced BFCproduced repairs refired research scriptSHA256 replaySHA256'.split());w.writerows(rows)
shutil.copy(p/'rbot.js',out/'RBot.js')
with zipfile.ZipFile(out/'RBot-Assault.wz','w',zipfile.ZIP_DEFLATED) as z:
 z.write(p/'rbot.js','multiplay/skirmish/rbot.js')
 z.writestr('multiplay/skirmish/rbot.json',json.dumps(dict(AI=dict(name='RBot',js='rbot.js',tip='Assault cannon build for RO_1v1Full_FIX'))))
with zipfile.ZipFile(out/'Replays.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for i in range(100):z.write(p/f'{i}.wzrp',f'{i:02}-'+('South' if i%2 else 'North')+'.wzrp')
for f in out.glob('*'):
 if f.suffix in ('.wz','.zip'):
  with zipfile.ZipFile(f) as z:assert not z.testzip()
