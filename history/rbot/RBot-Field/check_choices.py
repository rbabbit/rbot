import sys,types,shutil,tempfile,time
from unittest.mock import Mock,patch
from pathlib import Path
sys.path.insert(0,'local')
sys.modules['history']=types.SimpleNamespace(History=Mock)
sys.modules['maintenance']=types.SimpleNamespace(prune=lambda path:None)
import host,vps_player
from panel_server import Request
def send(action,key='rbot',style='current'):
 r=Request(data=dict(action=action,key=key,style=style,version=p.revision))
 r.dispatch(p)
 return r.reply.get_nowait()[0]
with tempfile.TemporaryDirectory() as root:
 h=Path(root)
 host.ROOT=h
 (h/'multiplay/skirmish').mkdir(parents=True)
 for style,source in [('current','rbot3.js'),('aggressive','aggressive.js'),('current','rbot3.js')]:
  host.choose_script(h,style)
  assert (h/'multiplay/skirmish/rbot3.js').read_bytes()==(Path('local')/source).read_bytes()
 def stub(root):
  s=Mock()
  s.recover.return_value=('rbot',False)
  s.page.return_value={}
  return s
 host.History=stub
 vps_player.GAME=h
 (h/'2c-RO_1v1Full_FIX.wz').write_bytes(b'fixture')
 gid='00000000-0000-4000-8000-000000000001'
 for style,exe in [('current','rbot-player'),('aggressive','rbot-aggressive')]:
  p=host.Pool()
  p.player.previous=h/'last-denial'
  p.player.rows=[dict(id=gid,reason='',name='Test',map='RO')]
  p.player.checked=time.time()
  with patch('subprocess.Popen') as start:
   start.return_value.stdout=[]
   start.return_value.poll.return_value=None
   assert send('join',gid,style)==200
   assert Path(start.call_args.args[0][0]).name==exe
   assert send('host')==409
   assert send('leave')==200
   start.return_value.poll.return_value=0
   p.tick()
  with patch.object(host,'launch') as launch:
   launch.return_value.pid=1234
   assert send('host','rbot',style)==200
   assert launch.call_args.args[-1]==style
   assert send('join',gid,style)==409
print('Both local modes passed selection and mutual exclusion')
