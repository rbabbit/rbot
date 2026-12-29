"""Event-driven native T4 training. No polling, external telemetry or evaluation matches."""
from timing_train import *
from timing_resume import sources,recover,validate_config,record_training,group_size,ready_to_update,failure
import concurrent.futures as cf
import threading,traceback,http.server,ctypes
from urllib.parse import urlsplit

PORT=11634
HTML=(HERE/'timing_board.html').read_text(encoding='utf8')
class Board:
    def __init__(self):
        self.cond=threading.Condition()
        self.active={};self.rows=[];self.marks=[]
        self.phase='Preparing';self.trained=0;self.end=False
        self.version=0;self.started=set();self.skipped=[]
    def state(self):
        return dict(phase=self.phase,count=len(self.rows),active=list(self.active.values()),
            trained=self.trained,marks=list(self.marks),end=self.end,
            wins=sum(x['outcome']==1 for x in self.rows),losses=sum(x['outcome']==-1 for x in self.rows),
            draws=sum(x['outcome']==0 for x in self.rows),
            accepted=len(self.rows),excluded=len(self.skipped),lastExclusion=self.skipped[-1]['idx'] if self.skipped else None,
            latest=self.rows[-1:-21:-1])
    def change(self):
        self.version+=1;self.cond.notify_all()
    def event(self,i,msg):
        with self.cond:
            if i not in self.active:return
            a=self.active[i];a['state']='Playing'
            if 'seconds' in msg:a['t']=msg['seconds']
            self.started.add(i);self.change()
            if len(self.started)==WIDTH:notify(f'{WIDTH} native games started. Trained on {self.trained} results. First new slots {sorted(self.started)}. http://127.0.0.1:{PORT}/')
    def reject(self,record):
        with self.cond:
            self.active.pop(record['idx'],None);self.skipped.append(record);self.change()
            save(OUT/'exclusions.json',self.skipped)
            save(OUT/'progress.json',self.state())
    def finished(self,r,restore=False):
        with self.cond:
            n=r['idx'];self.active.pop(n,None)
            self.rows.append(dict(n=n,t=r['seconds'],outcome=r['outcome'],at=r['firstAttack'],
                        w=r['actions'].get('withdraw',0),k=r['kills'],l=r['lost'],excluded=r.get('excluded',False)))
            self.change()
            if not restore:save(OUT/'progress.json',self.state())
    def publish(self,stage,trained=None,end=False):
        with self.cond:
            self.phase=stage;self.end=end
            if trained is not None:
                self.trained=trained
                if trained in MARKS and trained not in self.marks:self.marks.append(trained)
            self.change()
            s=self.state()
            save(OUT/'progress.json',s)
            snapshot=HTML.replace('/*STATE*/null',json.dumps(s).replace('<',r'\u003c')).replace('href="/replays/','href="replays/')
            (OUT/'Progress.html').write_text(snapshot,encoding='utf8')
board=Board()
class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        if self.headers.get('Host','').split(':')[0] not in ('127.0.0.1','localhost'):return self.send_error(403)
        path=urlsplit(self.path).path
        try:
            if path=='/events':
                self.send_response(200);self.send_header('Content-Type','text/event-stream')
                self.send_header('Cache-Control','no-cache');self.end_headers()
                last=-1
                while True:
                    with board.cond:
                        board.cond.wait_for(lambda:board.version!=last)
                        s=board.state();last=board.version
                    self.wfile.write(b'data: '+json.dumps(s).encode()+b'\n\n');self.wfile.flush()
                    if s['end']:return
            if path=='/':
                body=HTML.encode();mime='text/html; charset=utf-8'
            elif re.fullmatch(r'/replays/[1-9][0-9]{0,2}\.wzrp',path):
                file=OUT/path[1:]
                if not file.is_file():return self.send_error(404)
                body=file.read_bytes();mime='application/octet-stream'
            else:return self.send_error(404)
            self.send_response(200);self.send_header('Content-Type',mime)
            if path!='/':self.send_header('Content-Disposition','attachment; filename="T4-'+file.name+'"')
            self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        except (ConnectionError,TimeoutError):pass

sent=False
def notify(msg):
    global sent
    if sent:return
    sent=True
    print(msg,flush=True)
    if len(sys.argv)>1 and sys.argv[1].startswith('t4launch-'):
        try:
            with open('\\\\.\\pipe\\'+sys.argv[1],'wb',buffering=0) as f:f.write((msg+'\n').encode())
        except OSError:pass

def checkpoint(state,n):
    path=OUT/f'checkpoints/{n:03}'
    bot=package(path,arrays(state['net']),0)
    save(path/'network.json',state['net'])
    save(path/'state.json',state)
    js=zipfile.ZipFile(bot).read(ENTRY)
    subprocess.run(['node','--check','-'],input=js,check=True)
    save(path/'identity.json',dict(through=n,bot=sha(bot),params=sha(path/'network.json'),policySeed=seed_for(0)))
def warm():
    subprocess.run(['wsl.exe','-d','Ubuntu-24.04','--exec','/bin/true'],check=True)
def flight(i,net,through):
    folder=OUT/f'game{i:02}'
    if folder.exists():raise FileExistsError(folder)
    bot=package(folder,net,i)
    with board.cond:
        board.active[i]=dict(n=i,t=0,state='Loading')
        board.change()
    row=game(OUT,i,bot,'original',entrypoint='t4.js',on_event=board.event)
    row['trainedThrough']=through
    r,seq,windows=observed(row,net)
    out=OUT/f'replays/{i}.wzrp'
    shutil.copyfile(Path(row['job'])/'match.wzrp',out)
    assert sha(out)==r['replay']
    save(folder/'timing.json',dict(decisions=seq,orders=windows))
    return r,seq
def commit_batch(state,steps,history,batch):
    new,step=record_training(state,steps,batch)
    last=step['through']
    assert last==len(history)
    checkpoint(new,last)
    steps.append(step)
    save(OUT/'training.json',dict(steps=steps,results=sorted(history,key=lambda r:r['idx']),excluded=board.skipped))
    board.publish('Training',last)
    print(f"Trained on {last} / {TOTAL}   mean probability change {step['probabilityChange']:.6f}",flush=True)
    return new

def run():
    resumed='--resume' in sys.argv
    if resumed:
        config,state,history,steps,excluded,batch,seeds,hashes,attempt=recover()
        through=len(history)
        with board.cond:
            board.marks=[m for m in MARKS if m<=through]
            board.skipped=excluded
        for r in history:board.finished(r,restore=True)
        for r,_ in batch:
            history.append(r);board.finished(r,restore=True)
        save(OUT/'exclusions.json',excluded)
        evidence=OUT/f'resume-{attempt:03}'
        evidence.mkdir(exist_ok=False)
        for name in ('timing_run.py','timing_resume.py','timing_board.html'):
            shutil.copyfile(HERE/name,evidence/name)
        for name in ('run.json','training.json','progress.json','Progress.html','runner-error.txt'):
            old=OUT/name
            if old.is_file():shutil.copyfile(old,evidence/name)
        save(evidence/'restart.json',dict(fromCheckpoint=through,recovered=[r['idx'] for r,_ in batch],
             skipped=[e['idx'] for e in excluded],pid=os.getpid(),start=time.time()))
        save(OUT/'run.json',dict(config,pid=os.getpid(),resumed=time.time(),recovery=evidence.name))
        if (OUT/'runner-error.txt').exists():
            (OUT/'runner-error.txt').rename(evidence/'original-error.txt')
        if ready_to_update(through,len(batch)):
            state=commit_batch(state,steps,history,batch)
            through=len(history);batch=[]
    else:
        config=preflight()
        assert not (OUT/'run.json').exists()
        (OUT/'replays').mkdir()
        code=OUT/'source';code.mkdir()
        for f in HERE.iterdir():
            if f.suffix in {'.py','.js','.html'}:shutil.copyfile(f,code/f.name)
        shutil.copyfile(PROJECT/'external_runner.py',code/'external_runner.py')
        save(OUT/'run.json',dict(config,pid=os.getpid(),started=time.time(),url=f'http://127.0.0.1:{PORT}/'))
        state=initial_state(init());checkpoint(state,0)
        seeds,hashes=sources()
        history=[];steps=[];batch=[];attempt=through=0
    warm()
    board.publish('Training',through)
    def delayed(n,delay,net,trained):
        if delay:time.sleep(delay)
        return flight(n,net,trained)
    failures=0
    with cf.ThreadPoolExecutor(max_workers=WIDTH) as pool:
        while through<TOTAL:
            validate_config(config)
            net=arrays(state['net'])
            width=group_size(through)-len(batch)
            assert 1<=width<=WIDTH
            pending={}
            for k in range(width):
                attempt+=1
                pending[pool.submit(delayed,attempt,k*3.5,net,through)]=attempt
            for f in cf.as_completed(pending):
                i=pending[f]
                try:
                    r,seq=f.result()
                    if r['seed'] in seeds or r['replay'] in hashes:
                        raise ValueError('Repeated seed or replay')
                except Exception:
                    detail=traceback.format_exc();print(detail,flush=True)
                    (OUT/f'failure-{i:03}.txt').write_text(detail,encoding='utf8')
                    board.reject(failure(i,detail))
                    failures+=1
                    continue
                failures=0
                seeds.add(r['seed']);hashes.add(r['replay'])
                save(OUT/f'game{i:02}/verified.json',r)
                history.append(r);batch.append((r,seq));board.finished(r)
            # Failed attempts never count as a loss or enter the gradient. Learn
            # from valid peers immediately, unless that would strand a singleton.
            if ready_to_update(through,len(batch)):
                state=commit_batch(state,steps,history,batch)
                through=len(history);batch=[]
            if failures>=WIDTH or len(board.skipped)>max(12,len(history)//8):
                raise RuntimeError('Repeated failures. Saved valid games and suspended new launches.')
    assert through==len(history)==len({r['idx'] for r in history})==TOTAL
    assert {i for s in steps for i in s['eligible']}=={r['idx'] for r in history}
    assert all((OUT/f'checkpoints/{n:03}/identity.json').is_file() for n in MARKS)
    assert sha(ORIGINAL)==config['base']
    save(OUT/'finished.json',dict(ended=time.time(),games=TOTAL,accepted=sum(len(v['eligible']) for v in steps),
        attempts=attempt,excluded=[r['idx'] for r in board.skipped],
        wins=sum(r['outcome']==1 for r in history),losses=sum(r['outcome']==-1 for r in history),
        draws=sum(r['outcome']==0 for r in history),updates=len(steps),evaluationGames=0))
    board.publish('Training complete',TOTAL,True)
def main():
    keep=ctypes.windll.kernel32.SetThreadExecutionState
    server=None
    try:
        server=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        keep(0x80000001)
        run()
    except BaseException as exc:
        detail=traceback.format_exc()
        print(detail,flush=True)
        (OUT/'runner-error.txt').write_text(detail,encoding='utf8')
        notify('Launch or run failed. '+str(exc)[:130])
        board.publish('Stopped. See runner-error.txt',end=True)
    finally:
        keep(0x80000000)
    # The last report is also written as local HTML. Game workers have exited.
    if server:threading.Event().wait(3600*12)
if __name__=='__main__':main()
