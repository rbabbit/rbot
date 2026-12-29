"""Unattended BFC-only local evaluations for one frozen version."""
import ctypes,hashlib,html,json,msvcrt,os,shutil,subprocess,time,traceback,uuid
from pathlib import Path
import arena,compare,lab_status
from multiplayer import read,write

ROOT=Path(__file__).resolve().parent
DIR=ROOT/'bfc-714'
KEY='6b50aa72f8444191b9f4699c57794679'
HASH='38934e0b3ac5de425831c12af5a1a7f73d98994b44d0c51c7994971d77157888'
STOP=DIR/'stop'
STATUS=DIR/'status.json'

def save(s):
    s.update(updated=int(time.time()))
    write(STATUS,s)
    color='#64e8bf' if s['state']=='won' else '#ffbd51'
    link='<a href="winner.wzrp">Open winning replay</a>' if s['state']=='won' else ''
    rows=''.join('<tr><td>{game}</td><td>{outcome}</td><td>{duration}</td><td>{kills} / {losses}</td></tr>'.format(**r) for r in reversed(s['recent']))
    refresh='<meta http-equiv="refresh" content="15">' if s['state'] in ('playing','retrying') else ''
    page=f"""<!doctype html><meta charset=utf-8>{refresh}<meta name="viewport" content="width=device-width,initial-scale=1">
    <title>BFC test | Neural Lab</title><style>body{{background:#101419;color:#f2f4f7;max-width:750px;margin:7vh auto;padding:16px;font:17px/1.6 Segoe UI,sans-serif}}b,a{{color:{color}}}section{{background:#1c2129;padding:20px;border-radius:12px}}table{{width:100%;text-align:left}}td,th{{padding:8px;border-bottom:1px solid #303740}}small{{color:#a6b6c8}}</style>
    <b>WARZONE 2100 &nbsp; / &nbsp; NEURAL LAB</b><h1>MP-ee8265-714 vs BFC</h1>
    <section><b>{html.escape(s['message'])}</b><p>{s['games']} completed &nbsp; · &nbsp; {s['wins']} wins &nbsp; · &nbsp; {s['lost']} losses &nbsp; · &nbsp; {s['unresolved']} unresolved</p>{link}
    <small>Local test · Frozen weights · Stops at the first win</small></section>
    <h2>Recent games</h2><table><tr><th>Game</th><th>Result</th><th>Time</th><th>Kills / lost</th></tr>{rows}</table>
    <p><small>Last event {time.strftime('%H:%M:%S')} · {s['errors']} failed attempts · Run Stop after match.cmd in this folder to stop early.</small></p>"""
    tmp=DIR/'progress.tmp'
    tmp.write_text(page,encoding='utf8')
    tmp.replace(DIR/'progress.html')

def notify(title,msg):
    # User-facing notification only. No internet dependency.
    try:
        import winsound
        winsound.MessageBeep(winsound.MB_ICONASTERISK)
        ctypes.windll.user32.MessageBoxW(None,msg,title,0x40|0x10000)
    except Exception:traceback.print_exc()

def confirm(job,record,expected=HASH):
    result=read(job/'outcome.json')
    us,them=result['players']
    with (job/'match.wzrp').open('rb') as f:
        assert_header=f.read(4)==b'WZrp'
    if not (result['complete'] and assert_header and record['opponent']=='BFC'
            and not (job/'opponent.json').exists() and record['sha256']==expected and
            (us['position'],them['position'])==(0,1) and record['seconds']==result['seconds']):
        raise ValueError('Invalid game evidence')
    if record['outcome']!='winner':return False
    if (us['usertype']=='loser' or them['usertype']=='winner' or
        not (us['usertype']=='winner' or them['usertype']=='loser')):
        raise ValueError('No confirmed win')
    return True

def main():
    DIR.mkdir(exist_ok=True)
    lock=(DIR/'worker.lock').open('a+b')
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    if (DIR/'win.json').exists() or STOP.exists():return
    entry=compare.available()[0][KEY]
    if entry['bot_sha256']!=HASH:raise ValueError('Unexpected version')
    compare.verified(entry)
    s=read(STATUS,dict(games=0,wins=0,lost=0,unresolved=0,errors=0,recent=[]))
    s.update(bot=entry['name'],sha256=HASH,pid=os.getpid(),opponent='BFC')
    failed=0
    while not STOP.exists():
        if shutil.disk_usage(lab_status.RUNS).free < 5*1024**3:
            s.update(state='paused',message='Paused because disk space is low.');save(s);break
        job=lab_status.RUNS/('external-'+uuid.uuid4().hex)
        s.update(state='playing',job=job.name,message=f"Playing game {s['games']+1} against BFC")
        save(s)
        try:
            record=arena.evaluate(entry,'BFC',job=job,publish=False)
            won=confirm(job,record)
        except Exception as e:
            traceback.print_exc()
            s['errors']+=1;failed+=1
            s.update(state='retrying' if failed<3 else 'paused',message='Engine error · '+str(e)[:145])
            save(s)
            if failed>=3:break
            time.sleep(10)
            continue
        failed=0
        s['games']+=1
        s['wins']+=int(won)
        s['lost']+=int(record['outcome']=='loser')
        s['unresolved']+=int(record['outcome'] in ('timeout','draw'))
        record.update(game=s['games'],duration='%d:%02d'%divmod(record['seconds'],60))
        with (DIR/'matches.jsonl').open('a') as out:out.write(json.dumps(record)+'\n')
        s['recent']=(s['recent']+[record])[-12:]
        if won:
            replay=DIR/'winner.wzrp'
            shutil.copyfile(job/'match.wzrp',replay)
            record['replay_sha256']=hashlib.sha256(replay.read_bytes()).hexdigest()
            write(DIR/'win.json',record)
            s.update(state='won',message=f"Won game {s['games']} in {record['duration']} · Test stopped")
            save(s)
            with (ROOT/'external_bench.jsonl').open('a') as out:out.write(json.dumps(record)+'\n')
            notify('Warzone 2100 · BFC defeated',f"{entry['name']} beat BFC in {record['duration']} on game {s['games']}.\n\nReplay saved to {replay}")
            return
    if STOP.exists():
        s.update(state='stopped',message='Stopped after match');save(s)
    else:notify('BFC test paused',s['message'])

if __name__=='__main__':main()
