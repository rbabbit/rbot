import sys,tempfile,hashlib
from pathlib import Path
app=Path('/opt/opa-3v3')
sys.path[:0]=[str(app/'auto'),str(app)]
import host,vps_player,motion,banter,five_policy as f,trial5
assert f.APP==app/'reserve-chat1'
assert hashlib.sha256(f.SOURCE).hexdigest()=='26c3a4b5675dc416fa5d6a34cce27135553df15f56f387ffe02585210de92866'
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
