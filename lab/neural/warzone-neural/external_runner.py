"""Run a fixed Warzone 4.7 skirmish in a disposable WSL namespace."""
import contextlib,json,os,re,resource,shutil,subprocess as sp,sys,tempfile,time,zipfile
from pathlib import Path
import select
here=Path('/mnt/c/llama/install/wz')
kit=Path('/home/punkech/tmp.wy37k6CV7e')
job=Path(sys.argv[1]).resolve()
minutes=90 if sys.argv[2:]==['--minutes=90'] else 30
assert job.is_relative_to(here.parents[1]/'wz-runs')
if not re.fullmatch(r'(external|combined)-[a-f0-9]{32}',job.name):
    raise ValueError('Invalid job')
def send(**kw):print(json.dumps(kw),flush=True)
def exchange(line, h):
    frame=json.loads(line.split('LAB_OBS@',1)[1])
    send(observation=frame)
    if not select.select([sys.stdin],[],[],5)[0]:
        raise TimeoutError('External policy did not reply')
    data=json.loads(sys.stdin.readline(2048))
    if data['seq'] != frame['seq'] or data['time'] != frame['time']:
        raise ValueError('Stale policy reply')
    out=h/'multiplay/skirmish/decision.json'
    temp=out.with_suffix('.tmp')
    temp.write_text(json.dumps(data))
    temp.replace(out)
def fatal_error(raw):
    report_seen = spectator_seen = False
    for line in raw.splitlines():
        if '__REPORTextended__' in line:
            report_seen = True
        if '[makePlayerSpectator:' in line:
            spectator_seen = True
        known = (report_seen and spectator_seen
                 and '[setReticuleStats:396] Assert in Warzone:' in line
                 and '/src/src/hci.cpp:396' in line
                 and 'ButId >= 0' in line and 'NUMRETBUTS' in line)
        if known:
            continue
        if re.search(r'^error\s+\||Uncaught exception|Assert in Warzone|SyntaxError:|ReferenceError:|TypeError:', line):
            return line[:450]
    return None

def outcome(log,h):
    raw=log.read_text(errors='replace')
    bad=fatal_error(raw)
    if bad:raise ValueError(bad)
    if 'Local AI loaded 1' not in raw or 'exited normally' not in raw:raise ValueError('Engine or bot failed to start. '+raw[-500:])
    reports=list((h/'logs').glob('gamelog*'))
    if not reports:raise ValueError('No engine report.')
    frame=reports[-1]
    if frame.is_symlink() or not frame.is_file():raise ValueError('Missing results')
    report=json.JSONDecoder().raw_decode(frame.read_text().split('__REPORTextended__')[-1])[0]
    us,enemy=report['playerData'][:2]
    if us['ai']['scriptName']!=script or enemy['ai']['scriptName']!=opponent or report['gameTime']<1000:
        raise ValueError('Engine did not confirm both AI slots.')
    files=list((h/'replay').rglob('*.wzrp'))
    if len(files)!=1 or not files[0].is_file() or files[0].is_symlink() or files[0].stat().st_size<100:
        raise ValueError('Replay missing or incomplete.')
    shutil.copyfile(files[0],job/'match.wzrp')
    trace=h/'logs'/(Path(script).stem+'.0.log')
    if script in ('rbot3.js','t4.js') and trace.is_file() and not trace.is_symlink():
        shutil.copyfile(trace,job/trace.name)
    # Training-only second slot. Never write into the pinned opponent fixture.
    if opponent in ('SelfPlay.js','Parent.js'):
        other=h/'logs'/(Path(opponent).stem+'.1.log')
        if other.is_file() and not other.is_symlink():
            shutil.copyfile(other,job/'opponent.1.log')
    fields=('usertype','kills','droidsLost','droidsBuilt','droids','position','structureKills','structuresLost')
    send(complete=True,seconds=report['gameTime']//1000,players=[{k:x[k] for k in fields} for x in (us,enemy)])

with tempfile.TemporaryDirectory(prefix='llama-wz-') as tmp:
    h=Path(tmp)
    shutil.copytree(here/'fixture',h,dirs_exist_ok=True)
    with zipfile.ZipFile(job/'bot.wz') as z:
        for n in z.namelist():
            if not re.fullmatch(r'multiplay/skirmish/[A-Za-z0-9_./ -]+\.(?:js|json)',n) or '..' in n or '\\' in n:raise ValueError('Invalid mod entry')
            dest=h/n
            dest.parent.mkdir(exist_ok=True,parents=True)
            with dest.open('xb') as f:f.write(z.read(n))
        names=[n for n in z.namelist() if n.count('/')==2 and n.endswith('.json') and 'AI' in json.loads(z.read(n))]
        if len(names)!=1:raise ValueError('Expected one AI manifest')
        script=json.loads(z.read(names[0]))['AI']['js']
        if not re.fullmatch(r'[A-Za-z0-9_-]+\.js',script):raise ValueError('Invalid entry point')
    cfg=h/'tests/test.json'
    (h/'multiplay/skirmish/decision.json').write_text('{"seq":0}')
    data=json.loads(cfg.read_text())
    data['player_0'].update(name=script[:-3],ai='multiplay/skirmish/'+script)
    opponent='bfc_trainer.js'
    if (job/'opponent.json').exists():
        opponent=json.loads((job/'opponent.json').read_text())['script']
        if opponent not in ('GateHold.js','Version4.js','SelfPlay.js','Parent.js'):
            raise ValueError('Unknown sparring partner')
        code=(job/'opponent.js').read_bytes()
        if not 0<len(code)<2**21:raise ValueError('Opponent size')
        (h/'multiplay/skirmish'/opponent).write_bytes(code)
        (h/'multiplay/skirmish'/opponent).with_suffix('.json').write_text(
            json.dumps({'AI':{'js':opponent,'name':opponent[:-3]}}))
        data['player_1'].update(name=opponent[:-3],ai='multiplay/skirmish/'+opponent)
    cfg.write_text(json.dumps(data))
    gdb=h/'local.gdb'
    gdb.write_text(gdb.read_text().replace('OPPONENT',script[:-3]))
    cmd=['/usr/bin/bwrap','--die-with-parent','--unshare-all','--new-session','--clearenv',
         '--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64',
         '--proc','/proc','--dev','/dev','--tmpfs','/tmp','--ro-bind','/etc/ld.so.cache','/etc/ld.so.cache',
         '--ro-bind','/etc/fonts','/etc/fonts','--bind',str(h),'/game','--chdir','/game']
    for name in ['wz','data','lib','debugger']:
        cmd+=['--ro-bind',str(kit/name),'/kit/'+name]
    cmd+=['--setenv','HOME','/game','--setenv','PATH','/usr/bin','--setenv','LANG','C.UTF-8',
        '--setenv','LD_LIBRARY_PATH','/kit/lib:/kit/debugger/usr/lib/x86_64-linux-gnu',
        '/kit/debugger/usr/bin/gdb','-nx','-batch','-x','local.gdb','--args','/kit/wz','--datadir=/kit/data',
        '--configdir=/game','--skirmish=test.json','--autogame',f'--gametimelimit={minutes}','--headless','--nosound',
        '--portmapping=false','--enablecmdinterface=stdin','--gamelog-output=log,cmdinterface','--gamelog-frameinterval=30']
    resource.setrlimit(resource.RLIMIT_FSIZE,((384 if minutes==90 else 128)*1024**2,)*2)
    log=job/'engine.log'
    start=time.monotonic()
    gameover_at=None
    with log.open('wb') as fp,sp.Popen(cmd,cwd=h,stdout=sp.PIPE,stderr=sp.STDOUT,stdin=sp.PIPE) as proc:
        try:
            with proc.stdout as tail:
                partial=''
                while True:
                    if (job/'stop').exists():raise ValueError('Stopped by user.')
                    if time.monotonic()-start>(3600 if minutes==90 else 600):raise ValueError('Native runner watchdog expired.')
                    if not select.select([tail],[],[],.2)[0]:
                        continue
                    chunk=os.read(tail.fileno(),65536)
                    if not chunk:
                        proc.wait(timeout=10)
                        break
                    fp.write(chunk)
                    fp.flush()
                    partial+=chunk.decode(errors='replace')
                    lines=partial.split('\n')
                    partial=lines.pop()
                    text='\n'.join(lines)
                    for line in lines:
                        if line.startswith('LAB_OBS@'):
                            exchange(line,h)
                    if 'Local AI loaded 1' in text:send(running=True)
                    times=re.findall(r'Game State \[gameTime: (\d+)',text)
                    if times:send(seconds=int(times[-1])//1000)
                    if fatal_error(text) and 'Assert in Warzone:' not in text:
                        proc.kill()
                        break
                    # Allow the observed game-over UI assertion to finish.
                    if '[setReticuleStats:396] Assert in Warzone:' in text:
                        if gameover_at is None:gameover_at=time.monotonic()
                        if time.monotonic()-gameover_at>30:
                            proc.kill()
                            break

        finally:
            if proc.poll() is None:proc.kill()
    try:outcome(log,h)
    except Exception as e:
        send(error=str(e)[:1200])
        sys.exit(1)

