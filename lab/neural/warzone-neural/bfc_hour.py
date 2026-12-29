"""One-hour local BFC evaluation. Uses the serial worker's lock and evidence checks."""
import ctypes, hashlib, json, msvcrt, os, queue, shutil, time, traceback, uuid
from concurrent.futures import ThreadPoolExecutor
import bfc_until_win as b
from bfc_until_win import DIR, read, write, compare, arena, lab_status

def live(job):
    for line in reversed(lab_status.tail(job/'engine.log',131072).splitlines()):
        if line.startswith('LAB_ACK@'):
            try:
                a=json.loads(line[8:])
                return dict(job=job.name,seconds=a['time']//1000,decisions=a['seq'])
            except (ValueError,KeyError):
                continue
    return dict(job=job.name,seconds=0,decisions=0)

def persist(s):
    for i in range(5):
        try:
            b.save(s)
            return
        except PermissionError:
            if i==4:raise
            time.sleep(.1)

def log(path,r):
    with path.open('a') as out:
        out.write(json.dumps(r)+'\n')

def store(s,job,r,won):
    s['games']+=1
    s['wins']+=int(won)
    s['lost']+=int(r['outcome']=='loser')
    s['unresolved']+=int(r['outcome'] in ('timeout','draw'))
    r.update(game=s['games'],duration='%d:%02d'%divmod(r['seconds'],60),batch=s['started'])
    if won:
        replay=DIR/'winner.wzrp'
        shutil.copyfile(job/'match.wzrp',replay)
        r['replay_sha256']=hashlib.sha256(replay.read_bytes()).hexdigest()
        write(DIR/'win.json',r)
        s.update(state='won',message=f"Won game {s['games']} in {r['duration']} · Test stopped")
        log(b.ROOT/'external_bench.jsonl',r)
    log(DIR/'matches.jsonl',r)
    s['recent']=(s['recent']+[r])[-12:]

def run(s,entry):
    complete=queue.SimpleQueue()
    active={}
    pool=ThreadPoolExecutor(max_workers=12)
    start=time.time()
    deadline=time.monotonic()+3600
    until=time.strftime('%H:%M:%S',time.localtime(start+3600))
    s.pop('job',None)
    s.update(pid=os.getpid(),state='playing',started=start,deadline=start+3600,
             prior_games=s['games'],parallel=8,active=[],cancelled=0)
    failed=0
    next_save=0
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:
        while True:
            try:
                f=complete.get(timeout=1 if active else 0)
            except queue.Empty:
                f=None
            if f is not None:
                job=active.pop(f)
                try:
                    r=f.result()
                    won=b.confirm(job,r)
                except Exception:
                    traceback.print_exc()
                    failed+=1
                    s['errors']+=1
                    if failed>=3:
                        s.update(state='paused',message='Three consecutive failures. See hour-errors.log')
                        break
                else:
                    failed=0
                    store(s,job,r,won)
                    if won:break
                next_save=0
                if not complete.empty():continue
            if time.monotonic()>=deadline or time.time()>=s['deadline']:
                s.update(state='finished',message='One hour complete')
                break
            if shutil.disk_usage(lab_status.RUNS).free<5*1024**3:
                s.update(state='paused',message='Low disk space')
                break
            try:s['parallel']=max(1,min(12,int((DIR/'slots.txt').read_text(encoding='utf-8-sig'))))
            except (OSError,ValueError):pass
            drain=b.STOP.exists()
            if drain and not active:
                s.update(state='stopped',message='Stopped after active matches')
                break
            if not drain and deadline-time.monotonic()>5:
                while len(active)<s['parallel'] and not b.STOP.exists():
                    job=lab_status.RUNS/('external-'+uuid.uuid4().hex)
                    f=pool.submit(arena.evaluate,entry,'BFC',job=job,publish=False)
                    active[f]=job
                    f.add_done_callback(complete.put)
                    next_save=0
            if time.monotonic()>=next_save:
                s['active']=[live(job) for job in active.values()]
                label='Finishing' if drain else 'Running'
                s['message']=f"{label} {len(active)} games · {s['games']-s['prior_games']} completed this hour · Stops by {until}"
                persist(s)
                next_save=time.monotonic()+4
            if not active:time.sleep(.25)
    except Exception as exc:
        traceback.print_exc()
        s.update(state='paused',message=str(exc)[:180])
    finally:
        for f,job in active.items():
            if not f.done() and not f.cancel() and job.is_dir():
                (job/'stop').touch()
        s['cancelled']=len(active)
        s['active']=[]
        s['batch_games']=s['games']-s['prior_games']
        s['message']+=f" · {s['batch_games']} completed this hour"
        persist(s)
        pool.shutdown(wait=True,cancel_futures=True)
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
    if s['state']=='won':
        b.notify('Warzone 2100 · BFC defeated',s['bot']+' beat BFC. '+s['message']+'\nReplay saved to '+str(DIR/'winner.wzrp'))
    elif s['state']=='paused':
        b.notify('BFC test paused',s['message'])

if __name__=='__main__':
    with (DIR/'worker.lock').open('a+b') as lock:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        s=read(b.STATUS)
        if s['wins'] or (DIR/'win.json').exists() or s['state']!='stopped':
            raise SystemExit('Expected stopped serial test without a win')
        entry=compare.available()[0][b.KEY]
        if entry['bot_sha256']!=b.HASH or s['sha256']!=b.HASH or s['opponent']!='BFC':
            raise ValueError('Unexpected version or opponent')
        compare.verified(entry)
        if b.STOP.read_text().strip()!='one-hour-handoff':raise SystemExit('No handoff requested')
        b.STOP.unlink()
        run(s,entry)
