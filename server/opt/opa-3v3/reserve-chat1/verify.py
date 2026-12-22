import os,sys,json,time,hashlib,tempfile,queue
from pathlib import Path
from unittest.mock import patch
here=Path(__file__).resolve().parent
app=here.parent
sys.path[:0]=[str(here/'auto'),str(app/'auto'),str(app)]
import motion,policy,worker,cycle,vps_player,trial5,host,five_policy as f
style=f.STYLE
def changed(a,k):
 i=f.KEYS.index(k)
 return a[:i]+str(1-int(a[i]))+a[i+1:]
def fake(joining,seq,win,table):
 l=motion.Learner(style,joining)
 assert l.table==table
 if joining:l.feed('info    |13:17:55: [loadMultiScripts:589] RBot loaded in multiplayer slot 1\n')
 for i,k in enumerate(f.KEYS):l.feed(f'MOVE5 12002 {k.split(".")[0]} {k} {table[i]} 4 1 3 -2 -100 0\n')
 a=dict(game=dict(mapHash='a'*64,startDate=seq,maxPlayers=2,timeout=False,cheated=False),playerData=[dict(index=i,usertype='winner' if (i==int(joining))==win else 'loser') for i in range(2)])
 line=('RBEND ' if joining else '')+'__REPORTextended__'+json.dumps(a)+'__ENDREPORTextended__\n'
 l.feed(line);l.feed(line)
 assert l.done
def routes(td):
 t=motion.state(style)['champ']
 host.choose_script(td,style)
 assert (td/'multiplay/skirmish/rbot3.js').read_bytes()==f.code(t)
 c=vps_player.Player();gid='aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'
 c.rows=[dict(id=gid,name='fixture',reason='',map='RO')];c.checked=time.time();c.previous=td/'none'
 with patch('vps_player.subprocess.Popen') as launch,patch('vps_player.threading.Thread') as th,patch('vps_player.Path.read_text',return_value='MemAvailable: 555555 kB'):
  assert c.start(gid,style) and launch.called
  cmd=launch.call_args.args[0];env=launch.call_args.kwargs['env']
  assert env['RB_MOTION']==t and Path(cmd[0])==f.APP/'engine'
  assert th.call_args.kwargs['args'][1].table==t
  assert f.code(f.DEFAULT) in Path(cmd[0]).read_bytes()
  c.home.cleanup()
def main(td):
 assert hashlib.sha256((f.APP/'champion35.js').read_bytes()).hexdigest()=='a1b49b6c4ad3f3db215ccca44780be4604ddd29b6415d960551162344030d6d1'
 assert motion.code('original','400000')==(motion.APP/'original-motion.js').read_bytes()
 (td/'multiplay/skirmish').mkdir(parents=True)
 routes(td)
 fake(False,1,True,f.DEFAULT);fake(False,1,True,f.DEFAULT);fake(True,2,False,f.DEFAULT)
 d=motion.state(style);assert d['games']==d['learned']==2 and len(d['stats'])==27 and len(d['queue'])==2
 assert len(d['sample']['areas'])==5
 for invalid in ['1','2'*27,'a'*27,'0'*28]:
  try:f.code(invalid)
  except ValueError:continue
  raise AssertionError
 def fixture(key):
  d=motion.state(style);d.update(trial=None,queue=[changed(f.DEFAULT,key)])
  motion.save(style,d)
 with patch('worker.idle',return_value=True):
  fixture('flank.other.advance')
  with patch('worker.duel',side_effect=InterruptedError):worker.tick()
  assert motion.state(style)['trial']['scores']==[]
  with patch('worker.duel',return_value=(-1,[True,True])):worker.tick();worker.tick()
  assert motion.state(style)['champ']==f.DEFAULT and motion.state(style)['trial']==None
  for test in ['flank.other.advance','timing.rockets.formed','defence.close.inside']:
   fixture(test)
   with patch('worker.duel',return_value=(0,[False,False])):
    for _ in range(8):
     if not worker.pending():break
     worker.tick()
   assert not worker.pending() and motion.state(style)['champ']==f.DEFAULT
  for kind in ['flank.other.advance','defence.close.gate']:
   fixture(kind)
   wins=([0,1]*4 if 'other' in kind else [0,1,1,0]*2)
   with patch('worker.duel',side_effect=[(v,[True,True]) for v in wins]) as duel:
    for i in range(8):
     assert motion.state(style)['champ']==f.DEFAULT
     worker.tick()
    for i in range(0,8,2):assert duel.call_args_list[i].args[2]==duel.call_args_list[i+1].args[2]
   new=changed(f.DEFAULT,kind)
   assert motion.state(style)['champ']==new
   routes(td)
   for i in range(3):fake(i==1,str(i)+kind,False,new)
   assert motion.state(style)['champ']==f.DEFAULT and motion.state(style)['last']=='Rolled back'
 s=motion.state(style);s['seen']=['x'*64]*128;s['tries']={'k'*27+str(i):100 for i in range(60)}
 motion.save(style,s)
 print('PASS simulated host/join, dedup, bit validation, five areas, interruption, rejection, promotion and rollback. Bytes',motion.path(style).stat().st_size)
with tempfile.TemporaryDirectory() as q:
 policy.ROOT=worker.ROOT=Path(q)
 main(Path(q))
