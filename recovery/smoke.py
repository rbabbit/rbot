"""Offline smoke test with path relocation in a disposable staging tree."""
from restore import stage
from pathlib import Path
import os,sys,tempfile,subprocess
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)/'stage'
    stage(root)
    app=root/'opt/opa-3v3'
    for p in app.rglob('*.py'):
        b=p.read_bytes()
        for prefix in (b'/opt/',b'/var/lib/',b'/run/opa-3v3/'):
            b=b.replace(prefix,bytes(root)+prefix)
        p.write_bytes(b)
    sys.path[:0]=[str(app/'auto'),str(app)]
    import host, motion, rbarchive, public_matches, five_policy
    from hosting_off import disable
    host.ROOT.mkdir(parents=True,exist_ok=True)
    disable(app,host.ROOT)
    host.prepare()
    assert host.History(host.ROOT).recover()==('rbot',0)
    assert rbarchive.qualifies(600) and not rbarchive.qualifies(599)
    assert not public_matches.listed(['RBot','rbabbit'],1,'Finished')
    assert public_matches.listed(['RBot','Test'],2,'Finished')
    bits=motion.state(five_policy.STYLE)['champ']
    assert len(motion.code(five_policy.STYLE,bits))==len(five_policy.SOURCE)
    print('Profiles, maps, visibility, duration and restored champion OK',flush=True)
    motion.path(five_policy.STYLE).unlink()
    subprocess.run([sys.executable,'-B',str(app/'counter-e592af/validate.py')],check=True)
    import host as h, vps_player as v, time, queue
    from unittest.mock import patch
    base=app
    assert b'const rbFront' in h.gate_source()
    assert h.player_engine('gatehold').is_file()
    assert h.player_engine('original-repair')==base/'counter-e592af/engine'
    with tempfile.TemporaryDirectory() as tmp,patch.object(h.policy,'ROOT',Path(tmp)),patch.object(h.policy,'trim'),patch.object(h.subprocess,'Popen') as pop,patch.object(h.threading,'Thread') as th:
     for port in [2181,2182]:
      home=Path(tmp)/str(port)
      (home/'multiplay/skirmish').mkdir(parents=True)
      (home/'autohost').mkdir()
      proc=h.launch(port,queue.Queue(),'rbot','gatehold')
      assert proc.paired and '--autohost=sweep-seat.json' in pop.call_args.args[0]
      assert (home/'multiplay/skirmish/rbot3.js').read_bytes()==h.gate_source()
      proc.stdout.__iter__.return_value=['Opening listening socket']
      th.call_args.kwargs['target']()
      assert pop.call_args.args[0][0]==str(v.player_engine('gatehold'))
      assert '--join=127.0.0.1:'+str(port) in pop.call_args.args[0]
      print(port,'host command verified')
     gid='00000000-0000-0000-0000-000000000000'
     player=v.Player()
     player.previous=Path(tmp)/'previous'
     player.checked=time.time()
     player.rows=[dict(id=gid,reason='',name='test',map='RO_1v1Full_FIX')]
     assert player.start(gid,'gatehold') and player.target.startswith('flamer+cannon winning bot')
     assert pop.call_args.args[0][0]==str(v.player_engine('gatehold')) and '--lobbyjoin='+gid in pop.call_args.args[0]
     print('join command verified')
     player.home.cleanup()
    env=dict(os.environ,HOME=folder,LD_LIBRARY_PATH=f"{root}/opt/rbot-player47/lib:{app}/lib")
    for program in ['wz','gatehold-810e8d3a/engine','rb-off/rbot-player','counter-e592af/engine','auto/capture6','movement-0814bb73/engine','movement-0814bb73/original-engine']:
        if program=='rb-off/rbot-player':
            libraries=f'{app}/rb-off/lib:{app}/lib'
        elif program=='wz':
            libraries=str(app/'lib')
        else:
            libraries=env['LD_LIBRARY_PATH']
        result=subprocess.run([str(app/program),'--version'],env=dict(env,LD_LIBRARY_PATH=libraries),timeout=10,capture_output=True)
        print(program,result.returncode,(result.stdout+result.stderr)[:160],flush=True)
        result.check_returncode()
