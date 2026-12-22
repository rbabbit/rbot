import json,csv,sys,re,collections,subprocess,tempfile,concurrent.futures,shutil
from pathlib import Path
v=Path(sys.argv[1])
def header(p):
 with p.open('rb')as f:
  assert f.read(4)==b'WZrp'
  return json.loads(f.read(int.from_bytes(f.read(4),'big')))['gameOptions']
def scores(s):
 return [l for l in s.splitlines() if re.match(r'^ [01] \|',l)][-2:]
def verify(p):
 d=Path('/home/punkech/duel4d')
 dest=p.with_suffix('.playback')
 if not dest.exists():
  with tempfile.TemporaryDirectory(dir=d) as tmp:
   tmp=Path(tmp)
   (tmp/'home/replay/multiplay').mkdir(parents=True)
   shutil.copytree(d/'match78/home/maps',tmp/'home/maps')
   shutil.copy(p.with_suffix('.wzrp'),tmp/'home/replay/multiplay/duel.wzrp')
   shutil.copy(d/'inspect91/trace',tmp/'trace')
   cmd=(d/'run.sh').read_text().replace('timeout 100 ','')
   subprocess.run(['docker','run','--rm','--network','none','-v',str(tmp)+':/check','-v','/home/punkech/rb-field-kit:/home/punkech/rb-field-kit:ro','-w','/check','rbfield:build','bash','-ec',cmd],stdout=subprocess.DEVNULL,check=True)
   shutil.copy(tmp/'play.log',dest)
 q=dest.read_text()
 assert scores(q)==scores(p.read_text()) and len(scores(q))==2,(p,scores(q),scores(p.read_text()))
 print('matched',p,flush=True)
rows=[];pending=[]
for i in range(25):
 p=v/f'{i}.log'
 if not p.exists():continue
 s=p.read_text()
 if 'exited normally' not in s:continue
 assert 'error   |' not in s and 'Uncaught exception' not in s
 assert 'Local AI loaded 1' in s and 'Fixture seed '+str(949000+i) in s
 a=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
 r,o=a['playerData'][::1 if i%2==0 else -1]
 assert r['ai']['scriptName']=='adaptive.js' and o['ai']['scriptName']=='brand.js'
 assert not a['game']['timeout'] and not a['game']['cheated']
 assert sorted([r['usertype'],o['usertype']])==['loser','winner']
 old=header(Path('../mix')/f'{i}.wzrp');new=header(p.with_suffix('.wzrp'))
 assert old['game']==new['game'] and new['game']['gameTimeLimitMinutes']==0
 choice,=re.findall('^CANNON_CHOICE [0-9]+,(\\w+)',s,re.M)
 warn='Assert in Warzone' in s
 if warn:assert s.index('Assert in Warzone')>s.index('__REPORTextended__') and 'setReticuleStats' in s
 checks=re.findall('^CHECK (.*)',s,re.M)
 def fmt(t):return '%02d:%02d'%divmod(int(t)//1000,60)
 moves=re.findall('^(?:BRAND_PATROL|CLASSIC_PUSH) ([0-9]+)',s,re.M)
 rows.append(dict(index=i,priorSeed=old['randSeed'],seed=new['randSeed'],side='south' if i%2 else 'north',choice=choice,result=r['usertype'],time=fmt(a['gameTime']),push=fmt(moves[0]) if moves else '',kills=r['kills'],lost=r['droidsLost'],enemyHeals=max(int(c.split()[7]) for c in checks),enemyFacilities=max(int(c.split()[3]) for c in checks),warning=warn))
 if warn or (i%2==0 and r['usertype']=='winner' and not any(x['side']=='north' and x['result']=='winner' and x['choice']==choice for x in rows[:-1])):pending.append(p)
print(len(rows),collections.Counter((x['choice'],x['side'],x['result']) for x in rows),flush=True)
if rows:
 with (v/'scores.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if 'verify' in sys.argv:
 with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(verify,pending))
