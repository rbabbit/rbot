import sys,tempfile,hashlib
from pathlib import Path
app=Path('/opt/opa-3v3')
sys.path[:0]=[str(app/'auto'),str(app)]
if "stage" in sys.argv:sys.path.insert(0,str(app/"counter-e592af/stage"))
import host,vps_player,motion,banter,five_policy as f,trial5
assert f.APP==app/'counter-e592af'
assert hashlib.sha256(f.SOURCE).hexdigest()=='e592af620aab8a48d913cb42905b1f0dc8d4c36a075868ad6ae364f9a8b97b29'
assert f.SOURCE in (f.APP/'engine').read_bytes()
assert host.banter is vps_player.banter is banter
import inspect
assert "voice.feed(line)" in inspect.getsource(host.launch) and "voice" in vps_player.Player.read.__code__.co_varnames
t=motion.state(f.STYLE)['champ']
with tempfile.TemporaryDirectory() as h:
 p=Path(h);(p/'multiplay/skirmish').mkdir(parents=True)
 host.choose_script(p,f.STYLE,t)
 v=banter.Session(p)
 assert v.code==f.code(t) and trial5.tagged(v.code,1)!=v.code
 banter.DB=p/'db'
 v.select('a'*64)
 assert b'RBCHATMEM' not in v.script.read_bytes()
 v.feed('RBSAID 01')
 assert banter.records()=={'a'*64:'R01'}
print('Chat routes, engine, trial and live movement policy verified')
assert motion.state(f.STYLE)['champ']==f.DEFAULT
assert motion.code(f.STYLE,t)==f.SOURCE
assert motion.path(f.STYLE).name=='motion-counter-e592af.json'
assert motion.APP/motion.FILES[f.STYLE][1]==f.APP/'engine'
for i in range(27):
 alt=t[:i]+str(1-int(t[i]))+t[i+1:]
 assert sum(a!=b for a,b in zip(f.code(alt),f.SOURCE))==1
print('27 parameters OK, join engine and exact host script OK')
assert 'host.py' in host.__file__
assert '--gametimelimit=90' in inspect.getsource(host.launch)
assert vps_player.player_engine(f.STYLE)==motion.APP/motion.FILES[f.STYLE][1]
assert all('player_engine(style)' in inspect.getsource(x) and 'RB_MOTION=learner.table' in inspect.getsource(x) for x in (host.launch,vps_player.Player))
import json
with tempfile.TemporaryDirectory() as tmp:
 motion.policy.ROOT=Path(tmp)
 for join in (False,True):
  l=motion.Learner(f.STYLE,join)
  if join:l.feed('[loadMultiScripts:589] RBot loaded in multiplayer slot 1')
  l.feed('MOVE5 216502 allocation allocation.other.supported 1 605 0 0 1 47 0')
  assert len(l.frames)==1
  game=dict(game=dict(maxPlayers=2,mapHash='f'*64,timeout=False,startDate='test'),playerData=[dict(index=i,usertype='winner' if i==int(join) else 'loser') for i in range(2)])
  l.feed(('RBEND ' if join else '')+'__REPORTextended__'+json.dumps(game)+'__ENDREPORTextended__')
  assert l.done
 d=motion.state(f.STYLE)
 assert d['games']==2 and d['learned']==2 and d['queue']
 print('Isolated host and join learning check passed')
