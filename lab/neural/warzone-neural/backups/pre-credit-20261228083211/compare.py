"""Read-only, paired Warzone trials for combined multiplayer policies."""
import json, time, uuid, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import lab_status, version_manager as vm
from multiplayer import read, write, recordings

ROOT=Path(__file__).resolve().parent
REPORTS=ROOT/'comparisons'
RIVALS=('BFC','GateHold','Version4')
lock=threading.Lock()
worker=None
latest=None
stop=threading.Event()

def active():
    return worker is not None and worker.is_alive()

def available():
    rec=recordings()
    entries={v['id']:v for v in vm.versions.catalog(vm.STORE) if v['mode']=='combined' and v['id'] in rec}
    return entries,{key:r['parent'] for key,r in rec.items() if key in entries and r.get('parent') in entries}

def reports():
    return sorted(REPORTS.glob('*.json'),reverse=True)

def status():
    paths=reports()
    result=read(paths[0]) if paths else None
    if result and result['state']=='running':
        if not active():
            result['state']='interrupted'
        else:
            for row in result['trials']:
                if row['state']!='playing':continue
                job=lab_status.safe_job(str(lab_status.RUNS/row['job']))
                if job:
                    for line in reversed(lab_status.tail(job/'engine.log',131072).splitlines()):
                        if line.startswith('LAB_ACK@'):
                            try:
                                ack=json.loads(line[8:])
                                row.update(seconds=ack['time']//1000,decisions=ack['seq'])
                                break
                            except ValueError:pass
    return dict(running=active(),stopping=active() and stop.is_set(),current=result,
                past=[p.stem for p in paths[1:21]])

def previous(key):
    p=next((p for p in reports() if p.stem==key),None)
    return read(p) if p else None

def replay_allowed(job):
    return any(any(t.get('job')==job and t['state']=='finished' for t in read(p)['trials']) for p in reports())

def verified(entry):
    from train_combined import load_model
    root=vm.STORE/entry['id']
    manifest,js,_,policy,bot=vm.versions.unpack((root/'package.wzversion').read_bytes())
    if (manifest['id']!=entry['id'] or js!=(root/'rbot3.js').read_bytes() or
        policy!=(root/'policy.zip').read_bytes() or bot!=(root/'bot.wz').read_bytes() or
        vm.versions.digest(policy)!=entry['policy_sha256']):
        raise ValueError('Version files do not match '+entry['name'])
    return load_model(root/'policy.zip')

def compare_states(models,frames):
    import train_combined as agent
    import numpy as np
    import torch
    x=torch.tensor(np.stack([agent.observe(f) for f in frames]))
    with torch.no_grad():
        old,new=[[d.probs for d in m.policy.get_distribution(x).distribution] for m in models]
        diffs=torch.stack([a.argmax(1)!=b.argmax(1) for a,b in zip(old,new)],1)
        shifts=[float((a-b).abs().max()) for a,b in zip(old,new)]
    return dict(states=len(frames),changed=int(diffs.any(1).sum()),
                heads=dict(zip(agent.NAMES,diffs.sum(0).tolist())),shifts=dict(zip(agent.NAMES,shifts)))

def schedule(key,rival,rounds):
    global worker,latest
    entries,pairs=available()
    if (not isinstance(key,str) or key not in pairs or rival not in ('All',*RIVALS)
        or type(rounds)!=int or rounds not in (1,2,3,5)):raise ValueError('Invalid comparison')
    with lock:
        if active():raise RuntimeError('Comparison in progress')
        stop.clear()
        latest=REPORTS/(str(time.time_ns())+'.json')
        pair=[entries[pairs[key]],entries[key]]
        report=dict(id=latest.stem,state='running',created=int(time.time()),versions=pair,
            rounds=rounds,rival=rival,trials=[],games=recordings()[key]['games'])
        for index in range(rounds):
            for opponent in RIVALS if rival=='All' else (rival,):
                for side in (0,1):
                    report['trials'].append(dict(side=side,round=index+1,opponent=opponent,
                        job='external-'+uuid.uuid4().hex,state='queued'))
        write(latest,report)
        worker=threading.Thread(target=run,args=(report,latest),daemon=True)
        worker.start()

def run(report,path):
    import traceback
    try:
        import torch, arena, multiplayer as mp
        torch.set_num_threads(1)
        entries=report['versions']
        models=[verified(v) for v in entries]
        training=[]
        for game in report['games']:
            item=read(mp.CACHE/(str(game)+'.json'))
            if item and item['version']==entries[0]['id']:training.extend(r['frame'] for r in item['rows'])
        if training:report['source']=compare_states(models,training)
        trials=report['trials']
        fresh=[]
        with ThreadPoolExecutor(max_workers=2) as pool:
            for i in range(0,len(trials),2):
                if stop.is_set():break
                jobs={}
                for row in trials[i:i+2]:
                    job=lab_status.RUNS/row['job']
                    row['state']='playing'
                    task=pool.submit(arena.evaluate,entries[row['side']],row['opponent'],job=job,publish=False)
                    jobs[task]=row
                write(path,report)
                for task in as_completed(jobs):
                    row=jobs[task]
                    try:
                        result=task.result()
                        job=lab_status.RUNS/row['job']
                        frames=[json.loads(line[6:])['frame'] for line in (job/'rbot3.0.log').read_text().splitlines() if line.startswith('WZMP1@')]
                        if len(frames)!=result['decisions']:raise ValueError('Incomplete trace')
                        row.update({k:result[k] for k in ('outcome','kills','losses','decisions','seconds','accepted','sha256')})
                        row.update(state='finished',replay=True)
                        fresh.extend(frames)
                    except Exception as exc:
                        traceback.print_exc()
                        row.update(state='error',error=str(exc)[:220])
                    write(path,report)
                if fresh:report['offline']=compare_states(models,fresh)
                write(path,report)
                if any(t['state']=='error' for t in trials):break
        for v in entries:verified(v)
        report['state']='error' if any(x['state']=='error' for x in trials) else ('stopped' if any(x['state']=='queued' for x in trials) else 'finished')
    except Exception as exc:
        traceback.print_exc()
        report.update(state='error',error=str(exc)[:240])
    finally:
        for row in report['trials']:
            if row['state'] in ('queued','playing'):row['state']='skipped'
        report['ended']=int(time.time())
        write(path,report)
