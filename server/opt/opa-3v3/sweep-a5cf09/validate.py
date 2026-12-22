import sys,tempfile,hashlib
from pathlib import Path
app=Path('/opt/opa-3v3')
sys.path[:0]=[str(app/'auto'),str(app)]
if "stage" in sys.argv:sys.path.insert(0,str(app/"sweep-a5cf09/stage"))
import host,vps_player,motion,banter,five_policy as f,trial5
assert f.APP==app/'sweep-a5cf09'
assert hashlib.sha256(f.SOURCE).hexdigest()=='a5cf0972e6de06204d47ebb3afce773e36130316db102c1df0525d69e47cb98f'
assert f.SOURCE in (f.APP/'engine').read_bytes()
assert host.banter is vps_player.banter is banter
assert 'voice' in host.launch.__code__.co_cellvars and 'voice' in vps_player.Player.read.__code__.co_varnames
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
assert motion.path(f.STYLE).name=='motion-sweep-a5cf09.json'
assert motion.APP/motion.FILES[f.STYLE][1]==f.APP/'engine'
for i in range(27):
 alt=t[:i]+str(1-int(t[i]))+t[i+1:]
 assert sum(a!=b for a,b in zip(f.code(alt),f.SOURCE))==1
print('27 parameters OK, join engine and exact host script OK')
