"""Unattended native T6 session. The first scored match gates the remaining launches."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from t6_checks import preflight
from t6_game import *
import concurrent.futures as cf
import threading,time,traceback,http.server,ctypes
import timing_run as ui

PORT=11637
URL=f'http://127.0.0.1:{PORT}/'
HTML=(HERE/'t6_board.html').read_text(encoding='utf8')
class Feed(ui.Board):
    def __init__(self):
        super().__init__()
        self.updates=[]
        self.error=''
    def state(self):
        scores={}
        for label in ['train','eval']:
            v=[r['outcome'] for r in self.rows if r['group']==label]
            scores[label]=[v.count(i) for i in [1,-1,0]]
        return dict(count=len(self.rows),phase=self.phase,end=self.end,latest=self.rows[::-1],
            active=[a.copy() for a in self.active.values()],trained=self.trained,updates=self.updates[:],
            scores=scores,scouts=sum(r['moved'] for r in self.rows),error=self.error)
    def publish(self,phase=None,end=False):
        with self.cond:
            if phase:self.phase=phase
            self.end=end
            s=self.state()
            save(OUT/'progress.json',s)
            tmp=OUT/'Progress.tmp'
            tmp.write_text(HTML.replace('/*STATE*/null',json.dumps(s).replace('<',r'\u003c')),encoding='utf8')
            tmp.replace(OUT/'Progress.html')
            self.change()
    def event(self,i,msg):
        with self.cond:
            entry=self.active[i]
            if 'seconds' in msg:entry['t']=msg['seconds']
            entry['state']='Playing'
            if i not in self.started:
                self.started.add(i)
                if i==1:
                    save(OUT/'started.json',dict(first=i,url=URL,pid=os.getpid()))
                    print('Warzone loaded both slots for game 1.',flush=True)
                self.publish()
            else:self.change()
    def finish(self,r):
        with self.cond:
            i=r['idx'];self.active.pop(i,None)
            south=r['south']['completed']
            launch=next(iter(r['south']['pushes']),{})
            self.rows.append(dict(n=i,slot=i,group=r['phase'],t=r['seconds'],outcome=r['outcome'],k=r['kills'],
                l=r['lost'],moved=r['moved'],contact=r['firstContact'],push=launch,tanks=south.get('Cannon1Mk1',0),
                borgs=south.get('CyborgFlamer01',0)))
            self.publish()
class Handler(ui.Handler):
    def send_header(self,k,v):
        if k=='Content-Disposition':v=v.replace('T4-','T6-')
        super().send_header(k,v)
ui.board=board=Feed()
ui.OUT=OUT;ui.PORT=PORT;ui.HTML=HTML
def checkpoint(state,n):
    path=OUT/f'checkpoints/{n:03}'
    code=compile6(state,0)
    subprocess.run(['node','--check','-'],input=code,encoding='utf8',check=True)
    bot=pack5(path,code,'T6')
    save(path/'state.json',state)
    meta=dict(through=n,bot=sha(bot),state=sha(path/'state.json'),parent=PARENT)
    save(path/'identity.json',meta)
    return meta
def run(recovery=None):
    assert not (OUT/'run.json').exists()
    assert shutil.disk_usage(OUT).free>10*1024**3
    config=preflight()
    plan=extract()
    south=partner(plan)
    src=OUT/'source';src.mkdir()
    (OUT/'replays').mkdir()
    for f in [*HERE.iterdir(),PROJECT/'external_runner.py']:
        if f.suffix in ('.py','.js','.html'):shutil.copyfile(f,src/f.name)
    shutil.copyfile(HERE/'t6_handover.md',OUT/'README.md')
    save(OUT/'south-orders.json',plan)
    shutil.copyfile(south,OUT/'south.wz')
    with zipfile.ZipFile(south) as z:
        p=OUT/'south.js';p.write_bytes(z.read('multiplay/skirmish/rbot3.js'))
    opphash=sha(p)
    save(OUT/'run.json',dict(pid=os.getpid(),url=URL,started=time.time(),total=20,train=16,eval=4,parallel=8,
        minutes=90,config=config,opponent='Cannon and flamer replay proxy. Rally 120 live combat units before each offensive.',
        minimumAssault=120,previousBaseline=read(PREVIOUS/'checkpoints/000/identity.json'),
        opponent_js=opphash,opponent_archive=sha(south),mapName='RO_1v1Full_FIX',engine='4.7.0',north='T6',
        comparison='Frozen evaluation on new seeds from the same scenario. No T5 control arm.'))
    state=start();previous=checkpoint(state,0)
    assert previous==read(PREVIOUS/'checkpoints/000/identity.json'),'changed T6 starting weights or code'
    if recovery:
        old=read(recovery/'run.json')
        assert old['config']==read(OUT/'run.json')['config'] and old['opponent_archive']==sha(south)
        assert read(recovery/'checkpoints/000/identity.json')==previous
        assert (recovery/'game01/native.json').exists()
        save(OUT/'started.json',dict(first=1,url=URL,pid=os.getpid(),resumedFrom=str(recovery)))
    history=[];changes=[];seeds=set();hashes=set()
    ui.warm()
    def one(i,delay):
        if delay:time.sleep(delay)
        with board.cond:
            board.active[i]=dict(slot=i,group='train' if i<=16 else 'eval',state='Loading',t=0)
            board.change()
        try:
            result=flight(i,state,board.event,south,opphash,recovery)
            r=result[0]
            with board.cond:
                assert r['seed'] not in seeds and r['replay'] not in hashes,'duplicate seed or replay'
                assert r['seed']!=1015037416
                seeds.add(r['seed']);hashes.add(r['replay'])
                history.append(r)
                save(OUT/'results.json',sorted(history,key=lambda q:q['idx']))
                board.finish(r)
            return result
        except BaseException:
            (OUT/f'error-{i:02}.txt').write_text(traceback.format_exc(),encoding='utf8')
            with board.cond:
                board.active.pop(i,None)
                board.error=f'Game {i} failed verification. See error-{i:02}.txt.'
                board.publish()
            raise
    def parallel(ids):
        with cf.ThreadPoolExecutor(max_workers=8) as pool:
            flights=[pool.submit(one,i,n*3.5) for n,i in enumerate(ids)]
            return [f.result() for f in flights]
    board.publish('Training · validating the first native match')
    print('Ready',URL,'16 training + 4 frozen · first match included in 20',flush=True)
    first=one(1,0)
    if not first[0]['moved'] or not first[0]['receipts'].get('scout'):
        raise RuntimeError('First match has no confirmed scout movements. Check the trace before spending more games.')
    first_push=next(iter(first[0]['south']['pushes']),None)
    if not first_push or first_push['size']<120 or not first_push['advanced'] or not first_push['crossed']:
        raise RuntimeError('Game 1 did not confirm the 120-unit attack crossing midfield. Inspect the trace before continuing.')
    print('First push confirmed',first_push,flush=True)
    for end in (8,16):
        board.publish(f'Training · games {end-7}–{end}')
        batch=([first]+parallel(range(2,9))) if end==8 else parallel(range(9,17))
        assert len(batch)==8 and all(r['through']==end-8 for r,_,_ in batch)
        state,report=train(state,batch)
        current=checkpoint(state,end)
        assert current['state']!=previous['state'] and current['bot']!=previous['bot']
        report.update(before=previous,after=current)
        previous=current;changes.append(report)
        save(OUT/'training.json',changes)
        with board.cond:
            board.trained=end
            board.updates.append(dict(through=end,heads=len(report['heads'])))
            board.publish()
    frozen=copy.deepcopy(state)
    board.publish('Evaluation · games 17–20 with frozen weights')
    evaluation=parallel(range(17,21))
    assert state==frozen and state==read(OUT/'checkpoints/016/state.json')
    assert all(r['phase']=='eval' and r['through']==16 for r,_,_ in evaluation)
    assert len(history)==len(seeds)==len(hashes)==20
    assert sha(FROZEN/'T5.wz')==PARENT and sha(south)==sha(OUT/'south.wz')
    assert all(sha(OUT/'replays'/f"{r['idx']}.wzrp")==r['replay'] for r in history)
    save(OUT/'finished.json',dict(ended=time.time(),games=20,trained=16,evaluated=4,updates=2,
        flags={r['idx']:r['flags'] for r in history if r['flags']},scores=board.state()['scores'],
        gamesWithPush=sum(bool(r['south']['pushes']) for r in history),
        totalScoutMovements=board.state()['scouts'],checkpoint=previous))
    board.publish('20 games verified · training stopped',end=True)
def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--resume-from',type=Path)
    recovery=parser.parse_args().resume_from
    if OUT.exists():raise FileExistsError(OUT)
    server=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    OUT.mkdir()
    threading.Thread(target=server.serve_forever,daemon=True).start()
    keep=ctypes.windll.kernel32.SetThreadExecutionState
    try:
        keep(0x80000001)
        run(recovery)
    except BaseException:
        detail=traceback.format_exc()
        print(detail[-1200:],flush=True)
        (OUT/'runner-error.txt').write_text(detail,encoding='utf8')
        board.error=detail.strip().splitlines()[-1][:240]
        board.publish('Stopped · check runner-error.txt',end=True)
    finally:keep(0x80000000)
    threading.Event().wait(12*3600)
if __name__=='__main__':main()
