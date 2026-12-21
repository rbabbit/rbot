from pathlib import Path
import os,json,tempfile,subprocess as sp,shutil,time
APP=Path(__file__).resolve().parent
GAME=Path('/opt/opa-3v3')
LIB='/opt/rbot-player47/lib:/opt/opa-3v3/lib'
MAP='2c-RO_1v1Full_FIX.wz'
def duel(north,south,seed,ok=lambda: True,check=None,extras=None):
 with tempfile.TemporaryDirectory() as td:
  h=Path(td);sk=h/'multiplay/skirmish';sk.mkdir(parents=True)
  if extras:shutil.copytree(extras,sk/'bfc_trainer')
  (h/'maps').mkdir();(h/'tests').mkdir()
  shutil.copyfile(GAME/MAP,h/'maps'/MAP)
  cfg={'challenge':dict(bases=3,map='RO_1v1Full_FIX',maxPlayers=2,powerLevel=2,scavengers=0,alliances=0,techLevel=1,version=2)}
  for i,name in enumerate(['north','south']):
   (sk/(name+'.js')).write_bytes([north,south][i])
   (sk/(name+'.json')).write_text(json.dumps(dict(AI=dict(name=name,js=name+'.js',tip=name))))
   cfg['player_'+str(i)]=dict(team=i,position=i,ai='multiplay/skirmish/'+name+'.js',difficulty='Medium',name=name)
  (h/'tests/test.json').write_text(json.dumps(cfg))
  cmd=[str(Path('/opt/opa-3v3/movement-0814bb73/engine')),'--configdir='+td,'--datadir='+str(GAME/'data'),'--skirmish=test.json','--autogame','--gametimelimit=30','--headless','--nosound','--enablecmdinterface=stdin','--gamelog-output=cmdinterface','--portmapping=false']
  with (h/'log').open('w+') as out:
   if not ok():raise InterruptedError
   p=sp.Popen(cmd,env=dict(HOME=td,LD_LIBRARY_PATH=LIB,RB_TRIAL_SEED=str(seed),LANG='C.UTF-8'),cwd=td,stdin=sp.PIPE,stdout=out,stderr=sp.STDOUT)
   try:
    while p.poll() is None:
     time.sleep(.35)
     if not ok():raise InterruptedError
   finally:
    if p.poll() is None:p.kill();p.wait()
   out.seek(0);s=out.read(4000000)
  if ('EVAL5 ' if check else 'MOUT ') not in s or p.returncode or 'Offline north ready' not in s or 'error   |' in s or 'Exception:' in s or 'ReferenceError:' in s or 'TypeError:' in s:
   raise ValueError('engine failure '+str(p.returncode)+' '+str([l[:110] for l in s.splitlines() if 'error' in l.lower()][:3]))
  r=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
  g=r['game'];a,b=r['playerData']
  if g['cheated'] or g['mapHash']!='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40' or [g[k] for k in ('baseType','multiTechLevel','powerType','scavengers','alliancesType')]!=[2,1,2,0,0] or [a['position'],b['position']]!=[0,1] or min(a['droidsBuilt'],b['droidsBuilt'])<10:raise ValueError('invalid fixture')
  print('offline',seed,r['gameTime'],a['droidsBuilt'],b['droidsBuilt'],a['usertype'],b['usertype'],flush=True)
  if check:
   exercised=[False,False]
   for line in s.splitlines():
    if not line.startswith('EVAL5 '):continue
    fields=line.split()
    if len(fields)==12 and fields[4]==check and int(fields[6])>0:
     exercised[int(fields[1])]=True
   winner=-1 if g['timeout'] else int(b['usertype']=='winner')
   if not g['timeout'] and sorted([a['usertype'],b['usertype']])!=['loser','winner']:raise ValueError('incomplete')
   return winner,exercised
  if g['timeout']:return -1
  if sorted([a['usertype'],b['usertype']])!=['loser','winner']:raise ValueError('incomplete')
  return int(b['usertype']=='winner')
