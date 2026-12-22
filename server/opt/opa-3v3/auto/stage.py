import host,vps_player,policy,worker,tempfile,os,time,shutil
from pathlib import Path
from unittest.mock import patch,MagicMock
from weekly import clean
assert host.APP==Path('/opt/opa-3v3')
assert policy.BASE in (host.APP/'auto/engine').read_bytes()
with tempfile.TemporaryDirectory() as t:
 root=policy.ROOT=Path(t);home=root/'2181';(home/'multiplay/skirmish').mkdir(parents=True)
 for n in (policy.DEFAULT,policy.DEFAULT+[[100,10]]):
  policy.save('champ.json',{'net':n,'id':policy.digest(policy.render(n))})
  host.choose_script(home,"aggressive")
  script=(home/'multiplay/skirmish/rbot3.js').read_bytes()
  assert script==policy.render(n)
  client=vps_player.Player()
  gid='aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'
  client.rows=[dict(id=gid,name='fixture',reason='',map='RO')];client.checked=time.time()
  client.previous=root/'none'
  with patch('vps_player.subprocess.Popen') as launch,patch('vps_player.threading.Thread') as read:
   assert client.start(gid,'aggressive') and launch.called
   cmd=launch.call_args.args[0];env=launch.call_args.kwargs['env']
   assert cmd[0]=='/opt/opa-3v3/auto/engine' and env['RB_NUMERIC_NET']==policy.env(script)
   assert read.call_args.kwargs['args'][1].script==script
   client.home.cleanup()
 host.choose_script(home,'current')
 assert (home/'multiplay/skirmish/rbot3.js').read_bytes()==(host.APP/'rbot3.js').read_bytes()
 folder=home/'replay/multiplay';folder.mkdir(parents=True)
 for f in ['old.wzrp','new.wzrp','keep.db']:
  q=folder/f;q.touch()
  if f!='new.wzrp':os.utime(q,(1,1))
 clean(root,root/'old')
 assert {f.name for f in folder.iterdir()}=={'new.wzrp','keep.db'} and policy.selected()==script
 print('Verified host file, mocked joining handoff, learner snapshot and cleanup')
