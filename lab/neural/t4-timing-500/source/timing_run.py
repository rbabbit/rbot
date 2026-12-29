"""Event-driven native T4 training. No polling, external telemetry or evaluation matches."""
from timing_train import *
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
        self.version=0;self.started=set()
    def state(self):
        return dict(phase=self.phase,count=len(self.rows),active=list(self.active.values()),
            trained=self.trained,marks=list(self.marks),end=self.end,
            wins=sum(x['outcome']==1 for x in self.rows),losses=sum(x['outcome']==-1 for x in self.rows),
            draws=sum(x['outcome']==0 for x in self.rows),
            accepted=sum(not x['excluded'] for x in self.rows),excluded=sum(x['excluded'] for x in self.rows),
            latest=self.rows[-1:-21:-1])
    def change(self):
        self.version+=1;self.cond.notify_all()
    def event(self,i,msg):
        with self.cond:
            if i not in self.active:return
            a=self.active[i];a['state']='Playing'
            if 'seconds' in msg:a['t']=msg['seconds']
            self.started.add(i);self.change()
            if len(self.started)==WIDTH:notify(f'{WIDTH} native games started. http://127.0.0.1:{PORT}/')
    def finished(self,r):
        with self.cond:
            n=r['idx'];self.active.pop(n,None)
            self.rows.append(dict(n=n,t=r['seconds'],outcome=r['outcome'],at=r['firstAttack'],
                        w=r['actions'].get('withdraw',0),k=r['kills'],l=r['lost'],excluded=r.get('excluded',False)))
            self.change()
            save(OUT/'progress.json',self.state())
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
def blocks():
    n=0
    for target in MARKS[1:]:
        while n<target:
            last=min(n+WIDTH,target)
            yield n,last
            n=last
def run():
    config=preflight()
    assert not (OUT/'run.json').exists()
    warm()
    (OUT/'replays').mkdir()
    code=OUT/'source';code.mkdir()
    for f in HERE.iterdir():
        if f.suffix in {'.py','.js','.html'}:shutil.copyfile(f,code/f.name)
    shutil.copyfile(PROJECT/'external_runner.py',code/'external_runner.py')
    save(OUT/'run.json',dict(config,pid=os.getpid(),started=time.time(),url=f'http://127.0.0.1:{PORT}/'))
    state=initial_state(init());checkpoint(state,0)
    board.publish('Training',0)
    seeds=set();hashes=set();history=[];steps=[]
    for p in [T4ROOT/'T4-games.json',T4ROOT/'revision-2/T4-games.json',PROJECT.parent/'t4-command-verified/games.json',
              PROJECT.parent/'t4-command/games.json',PROJECT.parent/'t4-recovery/games.json',PROJECT.parent/'t4-recovery/reserve/games.json']:
        for old in read(p):seeds.add(old['seed']);hashes.add(old['replay'])
    gate=threading.Event()
    with cf.ThreadPoolExecutor(max_workers=WIDTH) as pool:
        for through,last in blocks():
            assert sha(ORIGINAL)==config['base'] and sha(HERE/'timing.js')==config['code']
            assert sha(FIX/'tests/test.json')==config['fixture'] and sha(FIX/'maps/2c-RO_1v1Full_FIX.wz')==config['map']
            net=arrays(state['net'])
            # Stagger launches to avoid identical time-based replay seeds.
            pending={};batch=[];errors=[]
            def delayed(n,delay):
                if delay:gate.wait(delay)
                return flight(n,net,through)
            for i in range(through+1,last+1):
                pending[pool.submit(delayed,i,(i-through-1)*3.5)]=i
            for f in cf.as_completed(pending):
                i=pending[f]
                try:
                    r,seq=f.result()
                    if r['seed'] in seeds or r['replay'] in hashes:
                        r['excluded']=True
                        r['reason']='Repeated seed or replay'
                    else:batch.append((r,seq))
                    seeds.add(r['seed']);hashes.add(r['replay'])
                    save(OUT/f'game{i:02}/verified.json',r)
                    history.append(r);board.finished(r)
                except Exception:
                    detail=traceback.format_exc();print(detail,flush=True)
                    (OUT/f'failure-{i:03}.txt').write_text(detail,encoding='utf8')
                    errors.append(i)
                    notify(f'Game {i} failed verification. See failure-{i:03}.txt')
                    with board.cond:
                        board.active.pop(i,None);board.phase='Checking fixture';board.change()
            if errors:raise RuntimeError(f'Failed native slots {errors}. Stopped before next batch.')
            assert len(batch)>=2
            batch.sort(key=lambda pair:pair[0]['idx'])
            prev=state['net']
            state,delta=update(state,batch)
            assert delta>0 and state['net']!=prev
            steps.append(dict(through=last,eligible=[r['idx'] for r,_ in batch],probabilityChange=delta,
                decisions=sum(len(q) for _,q in batch),step=state['step']))
            checkpoint(state,last)
            save(OUT/'training.json',dict(steps=steps,results=sorted(history,key=lambda r:r['idx'])))
            board.publish('Training',last)
            print(f'Through {last} / {TOTAL}   mean change {delta:.6f}',flush=True)
    assert len(history)==TOTAL and len({r['idx'] for r in history})==TOTAL
    assert all((OUT/f'checkpoints/{n:03}/identity.json').is_file() for n in MARKS)
    assert sha(ORIGINAL)==config['base']
    save(OUT/'finished.json',dict(ended=time.time(),games=TOTAL,accepted=sum(len(v['eligible']) for v in steps),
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
