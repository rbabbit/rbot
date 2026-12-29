"""Run only inside an isolated, disposable container without network access."""
import sys, os, queue, time, json, subprocess, shutil, threading
from pathlib import Path
assert set(os.listdir('/sys/class/net'))=={'lo'}
sys.path[:0]=['/opt/opa-3v3/auto','/opt/opa-3v3']
import host, live5
assert not Path('/var/lib/rblab').exists()
host.prepare()
events=queue.Queue()
port=2181
home=live5.ROOT/str(port)
(home/'config').write_text('[General]\nplayerName=Referee\nportMapping=0\nlobbyserver=http://127.0.0.1:19999\n')
p=host.launch(port,events,'rbot')
room=host.Room(port,p,'rbot')
opp=None
def reader():
    session=None
    for line in opp.stdout:
        text=line.decode(errors='replace')
        if text.strip()=='LIVE5_BOOT':
            session=live5.boot(opp,True)
        elif session and text.startswith('LIVE5/'):
            session.feed(text)
        elif text.startswith('RBEND __REPORTextended__'):
            print('join end report',len(text))
        elif 'error   ' in text: print('client error',text[:135])
start=time.monotonic()
last=-1
finished=False
try:
    while time.monotonic()-start<400:
        room.tick(time.monotonic())
        if time.monotonic()-start>55 and not p.loaded: raise RuntimeError("no T6")
        try:
            _,line=events.get(timeout=2)
        except queue.Empty:
            if time.monotonic()-start>50 and not p.loaded: raise RuntimeError('no player')
            continue
        if line is None:
            break
        if line.startswith('__WZROOMSTATUS__'):
            st=json.loads(line.split('__WZROOMSTATUS__')[1].split('__ENDWZROOMSTATUS__')[0])
            players=st.get('players',[])
            if len(players)==2 and players[0].get('name')=='RBot' and opp is None:
                print('Host slot',players[0].get('name'), 'connected',flush=True)
                path=Path('/tmp/opponent'); (path/'maps').mkdir(parents=True)
                shutil.copyfile(host.APP/host.MODES['rbot'][2],path/'maps'/host.MODES['rbot'][2])
                (path/'config').write_text('[General]\nplayerName=TestPeer\nportMapping=0\nlobbyserver=http://127.0.0.1:19999\n')
                opp=subprocess.Popen([str(live5.engine()),'--join=127.0.0.1:2181','--headless','--nosound','--portmapping=false','--datadir='+str(host.APP/'data'),'--configdir='+str(path),'--gamelog-output=cmdinterface'],cwd=path,env=dict(os.environ,HOME=str(path),LD_LIBRARY_PATH='/opt/rbot-player47/lib:/opt/opa-3v3/lib'),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                threading.Thread(target=reader,daemon=True).start()
            if p.learner and p.learner.seq!=last:
                l=p.learner
                assert not l.invalid
                last=l.seq
                print('slot',l.slot,'proposal',last,'accepted',dict(l.n),flush=True)
                if l.clock>0 and l.seq>=14 and opp.poll() is None:
                    print('Test peer disconnecting to check terminal handling',flush=True)
                    opp.terminate()
        if line.startswith(live5.PREFIX):
            report=json.loads(line[len(live5.PREFIX):-len(live5.END)])
            print('end',report['gameTime'],[r.get('usertype') for r in report['playerData']],flush=True)
            result=p.learner.finish(report)
            print('stored',result,live5.summary(),flush=True)
            assert result and live5.Session().w!=p.learner.w
            finished=True
            break
    assert p.loaded and p.learner and p.learner.slot==0 and sum(p.learner.n.values()) and not p.learner.invalid
    assert finished, 'missing terminal report'
    print('native pass, terminal report received:',finished)
finally:
    for x in (p,opp):
        if x and x.poll() is None:x.terminate()
