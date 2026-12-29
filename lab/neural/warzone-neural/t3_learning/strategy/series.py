"""T3 autonomous local series, eight isolated engines and an event-driven scoreboard."""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[var]='1'
from pathlib import Path
import concurrent.futures as cf,threading,json,time,traceback,sys,subprocess,shutil,ctypes
import experiment as exp
from experiment import ar,save,HERE,PARENT,FIXTURE
from bandit import utility,rank
from scoreboard import Board
SEED=exp.ROOT/'memory.json'
ROOT=exp.ROOT=ar.HOUR=exp.verify.ROOT=SEED.parent.parent/'strategy-500'
ROOT.mkdir(exist_ok=True)
GOAL=500
WIDTH=8
board=Board(ROOT,GOAL,WIDTH)
local=threading.local()
def atomic(path,data):
    tmp=path.with_suffix('.tmp')
    save(tmp,data)
    os.replace(tmp,path)

def engine(job):
    # Same WSL fixture as ar.base.run, relay existing engine messages to the page.
    wsl=ar.base.wsl
    args=['wsl.exe','-d','Ubuntu-24.04','--exec','/usr/bin/python3','-I','-u',
          wsl(ar.base.ROOT/'external_runner.py'),wsl(job)]
    result=None
    with (job/'runner.log').open('w') as err,subprocess.Popen(args,stdout=subprocess.PIPE,stdin=subprocess.PIPE,
            stderr=err,encoding='utf8',errors='replace',bufsize=1,creationflags=subprocess.CREATE_NO_WINDOW) as p:
        try:
            for line in p.stdout:
                msg=json.loads(line)
                if 'error' in msg:raise RuntimeError(msg['error'])
                if 'observation' in msg:raise RuntimeError('Expected standalone AI')
                if msg.get('running'):board.update(local.num,state='Playing')
                if 'seconds' in msg:board.update(local.num,seconds=msg['seconds'])
                if msg.get('complete'):result=msg
            if p.wait(timeout=15) or not result or (job/'match.wzrp').stat().st_size<100:
                raise RuntimeError('Missing completed game or replay')
        finally:
            if p.poll() is None:
                (job/'stop').touch()
                p.stdin.close()
                try:p.wait(timeout=6)
                except subprocess.TimeoutExpired:p.kill()
    save(job/'outcome.json',result)
    return result

def execute(num,label,model,meta,ctx):
    local.num=num
    # An aborted engine attempt produces no valid game. Never replay a completed result.
    for attempt in range(3):
        if ar.rows(label):break
        try:
            ar.run((label,label))
        except Exception:
            traceback.print_exc()
            if attempt>=2:raise
            board.update(num,state='Retrying',seconds=0)
    r,=ar.rows(label)
    assert ar.sha(ROOT/label/'bot.wz')==r['package']
    job=Path(r['job'])
    assert ar.sha(job/'match.wzrp')==r['replay']
    result=ar.read(job/'outcome.json')
    assert r['score']==ar.credit.native_score(job,result) and r['outcome']==ar.base.terminal_reward(result)
    board.update(num,state='Verifying')
    audit=None
    try:
        audit=exp.readback(r,meta,model)
    except Exception:
        # A valid native result still counts. Exclude incomplete telemetry from training.
        (ROOT/label/'audit-error.txt').write_text(traceback.format_exc(),encoding='utf8')
        traceback.print_exc()
    row=dict(num=num,version=label,plan=meta['plan'],context=ctx,job=r['job'],outcome=r['outcome'],seconds=r['seconds'],
             score=r['score'],package=r['package'],replay=r['replay'],reward=utility(r['outcome'],r['score']),
             learned=bool(audit),trained_through=meta['historyHash'])
    if audit:
        row.update(enemy=audit['enemy'],actual_mix=audit['actual_mix'],adherence=audit['adherence'])
    return row

def series():
    ar.base.run=engine
    model=exp.check_source()
    catalog=exp.catalog(model)
    names=model['brain']['catalog']['families']
    memory=ROOT/'memory.json'
    if not memory.exists():
        seed=ar.read(SEED)
        assert seed['fixture']==FIXTURE and seed['parent']==PARENT and len(seed['history'])==3
        atomic(memory,dict(seed=seed,results=[]))
    store=ar.read(memory)
    seed=store['seed']
    assert seed['fixture']==FIXTURE and seed['parent']==PARENT
    results=store['results']
    history=seed['history']+[r for r in results if r['learned']]
    done={r['num'] for r in results}
    assert len(done)==len(results)
    board.restore(results)
    todo=iter(i for i in range(1,GOAL+1) if i not in done)
    active={}
    def launch(pool):
        num=next(todo,None)
        if num is None:return
        assert shutil.disk_usage(ROOT).free>10*1024**3, 'Low disk space'
        ar.check()
        label=f'match{num:03d}'
        folder=ROOT/label
        occupied=[v[1] for v in active.values()]
        if (folder/'bot.wz').exists():
            # Resume a closed run with its existing immutable plans.
            pick=ar.read(folder/'selection.json')
            with exp.zipfile.ZipFile(folder/'bot.wz') as z:
                meta=json.loads(z.read('multiplay/skirmish/rbot3.js').decode().split('=',1)[1].split(';\n',1)[0])['strategy']
            assert pick['parent']==PARENT and meta['iteration']==num
        else:
            pick=rank(catalog['families'],names,history)
            # No duplicates of an identical full plan in flight. Pending games are not evidence.
            pick['index']=next(i for i,v in enumerate(pick['ranked']) if v['plan'] not in occupied)
            meta=exp.package(model,catalog,history,label,choice=pick,iteration=num)
        board.begin(num,meta['plan']['mix'])
        active[pool.submit(execute,num,label,model,meta,pick['context'])]=(num,meta['plan'])
    with cf.ThreadPoolExecutor(max_workers=WIDTH) as pool:
        for _ in range(WIDTH):launch(pool)
        while active:
            ready,_=cf.wait(active,return_when=cf.FIRST_COMPLETED)
            for future in ready:
                num,_=active.pop(future)
                row=future.result()
                assert row['num']==num and all(row['replay']!=v['replay'] for v in history)
                results.append(row)
                if row['learned']:history.append(row)
                atomic(memory,store)
                board.finish(row)
            for _ in ready:launch(pool)
    assert len(results)==GOAL
    atomic(ROOT/'next-strategy.json',rank(catalog['families'],names,history))
    ar.check()
    board.status('Complete')

def main():
    server=board.server()
    def work():
        # Prevent idle system sleep only for the duration of the foreground experiment.
        keep=ctypes.windll.kernel32.SetThreadExecutionState
        keep(0x80000001)
        try:series()
        except BaseException as ex:
            traceback.print_exc()
            board.status('Stopped · '+(str(ex) or type(ex).__name__)[:155])
        finally:keep(0x80000000)
    threading.Thread(target=work,daemon=True).start()
    server.serve_forever()
if __name__=='__main__':main()