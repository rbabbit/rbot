"""Local parallel BFC-only training. Keep experimental updates separate from verified winners."""
import ctypes, hashlib, html, json, msvcrt, os, queue, shutil, time, traceback, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import torch
import bfc_until_win as b
import bfc_hour as hour
import bfc_fit as fit
from bfc_until_win import DIR, read, write, compare, arena, lab_status

STOP=b.STOP
STATE=DIR/'practice.json' 
LOG=DIR/'practice-games.jsonl'

def render(s):
    esc=html.escape
    end=time.strftime('%H:%M:%S',time.localtime(s['deadline']))
    cards=''
    for side in ('candidate','control'):
        games=[r for r in s['results'] if r['side']==side and r['round']==len(s['updates'])]
        count=len(games)
        wins=sum(r['outcome']=='winner' for r in games)
        losses=sum(r['outcome']=='loser' for r in games)
        kd='—' if not count else '%.1f / %.1f'%(sum(r['kills'] for r in games)/count,sum(r['losses'] for r in games)/count)
        label='Learning bot' if side=='candidate' else 'Frozen control'
        cards+=f"<section><small>{label}</small><h2>{esc(s[side]['name'])}</h2>{wins} wins · {losses} losses · {count-losses-wins} draws / timed out<br>Average kills / lost &nbsp; {kd}</section>"
    versions=''.join(f"<tr><td>{u['name']}</td><td>{u['n']}</td><td>{u['steps']}</td><td>{u['changed']} / {u['states']}</td><td>{u['after'][:10]}</td></tr>" for u in reversed(s['updates']))
    running=''.join("<tr><td>%s</td><td>%d:%02d</td><td>%d</td></tr>"%(a['side'],a['seconds']//60,a['seconds']%60,a['decisions']) for a in s['active'])
    results=''.join(f"<tr><td>{r['label']}</td><td>{r['outcome']}</td><td>{r['kills']} / {r['losses']}</td><td><a href='{Path(r['job'],'match.wzrp').as_uri()}'>Replay</a></td></tr>" for r in reversed(s['results'][-24:]))
    refresh='<meta http-equiv="refresh" content="10">' if s['state'] in ('playing','training') else ''
    winner='<p><a href="winner.wzrp">Winning replay</a></p>' if s['state']=='won' else ''
    return f"""<!doctype html><meta charset=utf-8>{refresh}<meta name="viewport" content="width=device-width,initial-scale=1">
    <title>BFC practice · Neural Lab</title><style>body{{background:#101419;color:#f3f5f7;max-width:930px;margin:4vh auto;padding:16px;font:16px/1.5 Segoe UI,sans-serif}}
    b,a{{color:#64e8bf}}section{{background:#1c232d;padding:18px;border-radius:12px;flex:1}}div{{display:flex;gap:12px;flex-wrap:wrap}}
    table{{width:100%;text-align:left}}tr:hover{{background:#1c232d}}th,td{{padding:7px;border-bottom:1px solid #303740}}small,th{{color:#acbacb}}h2{{font-size:19px}}h1{{margin:6px 0}}p{{color:#ffc365}}</style>
    <small>WARZONE 2100 &nbsp; / &nbsp; LOCAL NEURAL LAB &nbsp; · &nbsp; {time.strftime('%H:%M:%S')}</small>
    <h1>Training against BFC</h1><b>{esc(s['message'])}</b>{winner}
    <p>{len(s['active'])} live · {len(s['results'])} completed since switch · {len(s['updates'])} PPO updates · Deadline {end}</p>
    <div>{cards}</div>
    <p>All rounds · {sum(r['side']=='candidate' and r['outcome']=='winner' for r in s['results'])} candidate wins in {sum(r['side']=='candidate' for r in s['results'])} games · {sum(r['side']=='control' and r['outcome']=='winner' for r in s['results'])} control wins in {sum(r['side']=='control' for r in s['results'])} games</p>
    <p><small>Current round only. Eight training games per round. After the initial fit, eight frozen comparison games per round. Only the learning games train the next version. Both use the same movement rules.</small></p>
    <h2>Verified checkpoints</h2><table><tr><th>New version</th><th>Games used</th><th>Steps added</th><th>Changed decisions*</th><th>Actor hash</th></tr>{versions}</table>
    <small>*States with at least one different preferred action across 12 held-out games. Win rate measures playing strength separately. Retained version: {esc(s['retained']['name'])}. The experimental model is evaluated before any promotion.</small>
    <h2>Live games</h2><table><tr><th>Side</th><th>Game time</th><th>Decisions</th></tr>{running}</table>
    <h2>Recent games</h2><table><tr><th>Version</th><th>Result</th><th>Kills / lost</th><th>Watch</th></tr>{results}</table>
    <p><small>{s['errors']} errors · No VPS changes · Run Stop after match.cmd here to finish the current batch and stop.</small></p>"""

def persist(s):
    s['updated']=int(time.time())
    for i in range(5):
        try:
            write(STATE,s)
            tmp=DIR/'progress.tmp'
            tmp.write_text(render(s),encoding='utf8')
            tmp.replace(DIR/'progress.html')
            return
        except PermissionError:
            if i==4:raise
            time.sleep(.1)

def play(s,pool,end):
    active={}
    q=queue.SimpleQueue()
    failures=0
    def start(side):
        job=lab_status.RUNS/('external-'+uuid.uuid4().hex)
        f=pool.submit(arena.evaluate,s[side],'BFC',job=job,publish=False)
        active[f]=(side,job)
        f.add_done_callback(q.put)
    s.update(state='playing',message=f"Round {1+len(s['updates'])} · Collecting games")
    refresh=0
    try:
        for side,n in [('control',0 if s['control']['id']==s['candidate']['id'] else 8),('candidate',8)]:
            compare.verified(s[side])
            done=sum(r['side']==side and r['round']==len(s['updates']) for r in s['results'])
            for _ in range(n-done):
                if time.monotonic()<end:start(side)
        while active:
            if time.monotonic()>=end or time.time()>=s['deadline']:return False
            if time.monotonic()>=refresh:
                s['active']=[dict(hour.live(job),side=side) for side,job in active.values()]
                if STOP.exists():s['message']='Stopping after this round'
                persist(s)
                refresh=time.monotonic()+4
            try:f=q.get(timeout=1)
            except queue.Empty:continue
            side,job=active.pop(f)
            try:
                r=f.result()
                game=fit.checked_game(s[side],r)
                r['native']=game['native']
            except Exception:
                traceback.print_exc()
                failures+=1
                s['errors']+=1
                if failures>=3:raise
                if time.monotonic()<end:start(side)
                continue
            r.update(side=side,round=len(s['updates']))
            s['results'].append(r)
            hour.log(LOG,r)
            refresh=0
        current=[r for r in s['results'] if r['round']==len(s['updates'])]
        if qualifies(current):
            r=next(r for r in current if r['side']=='candidate' and r['outcome']=='winner')
            replay=DIR/'winner.wzrp'
            shutil.copyfile(Path(r['job'])/'match.wzrp',replay)
            r['replay_sha256']=hashlib.sha256(replay.read_bytes()).hexdigest()
            write(DIR/'win.json',r)
            hour.log(b.ROOT/'external_bench.jsonl',r)
            s.update(retained=s['candidate'],state='won',message=f"{r['label']} beat BFC repeatedly and outscored the frozen control")
            return False
        return True
    finally:
        for f,(_,job) in active.items():
            if not f.done() and not f.cancel() and job.is_dir():
                (job/'stop').touch()
        s['active']=[]

def qualifies(rows):
    # A single favourable match, a control win or a tie cannot promote a bot.
    if len(rows)!=16 or len({r['job'] for r in rows})!=16:return False
    trials=[[r for r in rows if r['side']==side] for side in ('candidate','control')]
    if any(len(group)!=8 or len({r['sha256'] for r in group})!=1 for group in trials):return False
    if trials[0][0]['sha256']==trials[1][0]['sha256']:return False
    def wins(group):return sum(r['outcome']=='winner' for r in group)
    def points(group):return 2*wins(group)+sum(r['outcome'] in ('draw','timeout') for r in group)
    candidate,control=trials
    return wins(candidate)>=2 and wins(candidate)>wins(control) and points(candidate)>points(control)

def run(s,probe):
    end=time.monotonic()+max(0,s['deadline']-time.time())
    pool=ThreadPoolExecutor(max_workers=12)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:
        while end-time.monotonic()>5 and time.time()<s['deadline']:
            if shutil.disk_usage(lab_status.RUNS).free<5*1024**3:raise RuntimeError('Low disk space')
            if STOP.exists():break
            if not play(s,pool,end):break
            s.update(state='training',message='Updating PPO and checking the saved version')
            persist(s)
            rows=[r for r in s['results'] if r['side']=='candidate' and r['round']==len(s['updates'])]
            if len(rows)!=8:raise ValueError('Incomplete learning batch')
            if time.monotonic()>=end or STOP.exists():break
            child,proof=fit.fit(s['candidate'],rows,probe,s['tag']+'-%02d'%(len(s['updates'])+1))
            if s['updates'] and proof['before']!=s['updates'][-1]['after']:raise ValueError('Broken checkpoint chain')
            s.update(candidate=child)
            s['updates'].append(proof)
            persist(s)
        if s['state']!='won':
            s.update(state='finished',message='Stopped by request' if STOP.exists() else 'Time limit reached')
    except Exception as e:
        traceback.print_exc()
        s.update(state='paused',message='Training paused · '+str(e)[:180])
    finally:
        pool.shutdown(wait=True,cancel_futures=True)
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
        persist(s)
    if s['state']=='won':
        b.notify('Warzone 2100 · BFC defeated',s['message']+'\n'+str(DIR/'winner.wzrp'))
    elif s['state']=='paused':b.notify('Training paused',s['message'])

def fresh(parent,minutes):
    # Separate evidence directory. Never overwrite or resume a historical run
    # containing the previous controller and reward contract.
    global DIR,STATE,LOG,STOP
    if not 1<=minutes<=60:raise ValueError('Choose 1 to 60 minutes')
    source=next(v for v in fit.vm.versions.catalog(fit.vm.STORE) if v['name']==parent and v['mode']=='combined')
    compare.verified(source)
    held=read(b.DIR/'practice-start.json')
    probe=fit.probe_frames(held['baseline'],held['probe'])
    start=time.time()
    tag='BFC-native-'+str(int(start))
    DIR=b.ROOT/tag
    DIR.mkdir()
    STATE=DIR/'practice.json'
    LOG=DIR/'practice-games.jsonl'
    STOP=DIR/'stop'
    (DIR/'Stop after match.cmd').write_text('@echo off\necho stop > "%~dp0stop"\n')
    control=fit.publish(tag+'-00',fit.vm.STORE/source['id']/'policy.zip',
                        dict(reference=source['id'],source='combined'))
    if control['policy_sha256']!=source['policy_sha256']:raise ValueError('Changed baseline')
    s=dict(started=start,deadline=start+60*minutes,tag=tag,control=control,
           candidate=control,retained=control,updates=[],state='playing',message='Starting baseline',
           active=[],errors=0,results=[],pid=os.getpid())
    print(DIR/'progress.html',flush=True)
    persist(s)
    run(s,probe)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Start a separate local native-score BFC practice run')
    parser.add_argument('--fresh',required=True,metavar='COMBINED_VERSION')
    parser.add_argument('--minutes',type=int,default=60)
    args=parser.parse_args()
    torch.set_num_threads(1)
    with (b.DIR/'worker.lock').open('a+b') as lock:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        fresh(args.fresh,args.minutes)
