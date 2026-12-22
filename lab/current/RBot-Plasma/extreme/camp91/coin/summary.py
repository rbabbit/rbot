from pathlib import Path
import re,json,csv,collections,hashlib
def header(p):
 with p.open('rb') as f:
  assert f.read(4)==b'WZrp'
  d=json.loads(f.read(int.from_bytes(f.read(4),'big')))['gameOptions']
  return {k:v for k,v in d['game'].items() if k!='name'},d['randSeed']
origin,_=header(Path('/home/punkech/duel4d/match78/home/replay/multiplay/duel.wzrp'))
rows=[]
for name,total in [('mix',25),('camp',2),('rox',2)]:
 assert Path(name+'.js').read_bytes()==Path('mix.js').read_bytes()
 for i in range(total):
  p=Path(name)/str(i)
  if not p.with_suffix('.log').exists():continue
  s=p.with_suffix('.log').read_text()
  if 'exited normally' not in s:continue
  assert 'Uncaught exception' not in s and 'error   |' not in s
  choices=re.findall(r'^CANNON_CHOICE (\d+),(\w+)',s,re.M)
  assert len(choices)==(1 if name=='mix' else 0),p
  if name=='mix':
   t,choice=choices[0]
   assert ('\nBRAND ' in s)==(choice=='Brandox3')
  else:
   choice='siege' if name=='camp' else 'rocket'
   t=re.search('^'+('SIEGE' if name=='camp' else 'ROCKET_PRIORITY')+r' (\d+)',s,re.M)[1]
  warn='Assert in Warzone' in s
  if warn:assert s.find('__REPORTextended__')<s.find('Assert in Warzone') and 'setReticuleStats' in s
  stopped=p.with_suffix('.stopped').exists()
  if stopped:
   state='unresolved';end=int(p.with_suffix('.stopped').read_text());kills=lost=''
  else:
   ds=[json.JSONDecoder().raw_decode(x)[0] for x in s.split('__REPORTextended__')[1:]]
   a=ds[-1]
   assert not a['game']['cheated'] and not a['game']['timeout']
   bot=a['playerData'][i%2]
   assert bot['ai']['scriptName']=='adaptive.js'
   state=bot['usertype'];end=a['gameTime'];kills=bot['kills'];lost=bot['droidsLost']
   assert all(x['playerData'][i%2]['usertype'] in (state,'contender') for x in ds)
  g,seed=header(p.with_suffix('.wzrp'))
  assert g==origin,(p,g)
  c=re.findall('^CHECK (.*)',s,re.M)
  def fmt(t):return '%02d:%02d'%divmod(int(t)//1000,60)
  rows.append(dict(test=name,index=i,seed=seed,spawn='south' if i%2 else 'north',choice=choice,decision=fmt(t),result=state,time=fmt(end),kills=kills,lost=lost,reticuleWarning=warn,enemyRepairCentres=max([int(j.split()[3]) for j in c],default=''),enemyHeals=max([int(j.split()[7]) for j in c],default=''),patrolStarts=s.count('BRAND_PATROL '),twinCannons=s.count('HalfTrack Cannon6TwinAslt'),wheels=s.count(' wheeled01 ')))
print(len(rows),collections.Counter((x['choice'],x['result'])for x in rows))
print('warnings',[x['index']for x in rows if x['reticuleWarning']])
if rows:
 with open('games.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
