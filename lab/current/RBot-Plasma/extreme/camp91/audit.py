import json,re,csv,statistics,sys,hashlib
from pathlib import Path
def header(f):
 with open(f,'rb') as h:
  assert h.read(4)==b'WZrp'
  a=json.loads(h.read(int.from_bytes(h.read(4),'big')))['gameOptions']
  g=a['game'].copy()
  g.pop('name')
  return g,a['randSeed']
source,_=header('/home/punkech/duel4d/inspect91/home/replay/multiplay/duel.wzrp')
folder=Path(sys.argv[1])
rows=[]
def stamp(ms):
 s=int(ms)//1000
 return '%02d:%02d'%divmod(s,60)
for i in range(25):
 f=folder/str(i)
 if not f.with_suffix('.log').exists():continue
 log=f.with_suffix('.log').read_text()
 if 'exited normally' not in log:continue
 assert not any(v in log for v in ['error   |','Uncaught exception','Assert in Warzone'])
 a=json.JSONDecoder().raw_decode(log.split('__REPORTextended__')[-1])[0]
 assert not a['game']['cheated'] and not a['game']['timeout']
 g,seed=header(f.with_suffix('.wzrp'))
 assert g==source
 p,q=a['playerData'][::1 if not i%2 else -1]
 assert p['ai']['scriptName']=='adaptive.js' and q['ai']['scriptName']=='black.js'
 assert (p['usertype'],q['usertype']) in [('winner','loser'),('loser','winner')]
 def match(k):
  m=re.search('^'+k+r' (\d+)',log,re.M)
  return stamp(m[1]) if m else ''
 rows.append(dict(file=f.name+'.wzrp',fixture=int(re.search('Fixture seed (\\d+)',log)[1]),replaySeed=seed,spawn='south' if i%2 else 'north',result=p['usertype'],duration=stamp(a['gameTime']),siege=match('SIEGE'),push=match('BREACH'),AA=match('AA_LOCK'),kills=p['kills'],lost=p['droidsLost'],enemyBunkers=len(re.findall('^DEFENCE .*Bunker',log,re.M)),mechanics=log.count('MECHANIC '),unitsGainingHPNearMechanic=len(set(re.findall('^NEAR_MECH [0-9]+,([0-9]+)',log,re.M))),fiveRepairBays=bool(re.search('^CENTRES [0-9]+ 5 ',log,re.M)),mortars=len(re.findall('^RBUNIT .* Mortar',log,re.M)),wheels=len(re.findall('^RBUNIT .* wheeled',log,re.M))))
print(len(rows),'games',sum(r['result']=='winner' for r in rows),'wins',len(set(r['replaySeed'] for r in rows)),'replay seeds')
if rows:
 for k in list(rows[0])[5:]:
  a=[r[k] for r in rows];print(k,min(a),max(a),sum(map(bool,a)))
 print(max(rows,key=lambda x:x['unitsGainingHPNearMechanic']))
 with (folder/'results.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
