"""Local event-driven 60 + 20 + 20 trial. No live model updates during evaluation."""
from t5_game import *
from t5_checks import run_checks
from timing_resume import sources
import timing_run as ui
import concurrent.futures as cf
import ctypes, http.server, os, threading, time, traceback

PORT=11635
URL=f'http://127.0.0.1:{PORT}/'
HTML=(HERE/'t5_board.html').read_text(encoding='utf8')
OUT=ROOT5
def tag(slot):
    if slot<=60:return 'train'
    return 'T5' if (slot-61)%2==((slot-61)//2+1)%2 else 'T4'
class Feed(ui.Board):
    def __init__(self):
        super().__init__()
        self.updates=[]
    def state(self):
        scores={}
        for k in ('train','T5','T4'):
            r=[a['outcome'] for a in self.rows if a['group']==k]
            scores[k]=[r.count(x) for x in (1,-1,0)]
        return dict(phase=self.phase,active=[dict(a) for a in self.active.values()],
            count=len(self.rows),trained=self.trained,end=self.end,excluded=len(self.skipped),
            scores=scores,latest=self.rows[::-1],updates=self.updates[:])
    def publish(self,phase=None,end=False):
        with self.cond:
            if phase:self.phase=phase
            self.end=end
            s=self.state()
            save(OUT/'progress.json',s)
            page=HTML.replace('/*STATE*/null',json.dumps(s).replace('<',r'\u003c'))
            tmp=OUT/'Progress.tmp'
            tmp.write_text(page,encoding='utf8')
            tmp.replace(OUT/'Progress.html')
            self.change()
    def event(self,i,msg):
        with self.cond:
            if i not in self.active:return
            a=self.active[i];a['state']='Playing'
            if 'seconds' in msg:a['t']=msg['seconds']
            self.started.add(i);self.change()
            if len(self.started)==8 and not (OUT/'started.json').exists():
                self.publish()
                save(OUT/'started.json',dict(ids=sorted(self.started),url=URL,active=len(self.active)))
    def finish(self,r):
        with self.cond:
            self.active.pop(r['idx'],None)
            self.rows.append(dict(n=r['idx'],slot=r['slot'],group=tag(r['slot']),t=r['seconds'],
                 outcome=r['outcome'],k=r['kills'],l=r['lost'],at=r['firstAttack'],
                 repair=r['repairsObserved'],used=sum(map(sum,r['receipts'].values()))))
            self.publish()
    def skip(self,i,slot,reason):
        with self.cond:
            self.active.pop(i,None)
            self.skipped.append(dict(idx=i,slot=slot,reason=reason))
            save(OUT/'exclusions.json',self.skipped)
            self.publish()
class Handler(ui.Handler):
    def send_header(self,k,v):
        if k=='Content-Disposition':v=v.replace('T4-','WZ-trial-')
        super().send_header(k,v)
ui.board=board=Feed()
ui.HTML=HTML;ui.OUT=OUT;ui.PORT=PORT

def checkpoint(state,n):
    folder=OUT/f'checkpoints/{n:03}'
    candidate=compile5(state['timing']['net'],state['extra'],0)
    subprocess.run(['node','--check','-'],input=candidate,encoding='utf8',check=True)
    bot=pack5(folder,candidate,'T5')
    save(folder/'state.json',state)
    meta=dict(through=n,bot=sha(bot),state=sha(folder/'state.json'))
    save(folder/'identity.json',meta)
    return meta

def run():
    config=run_checks()
    assert not (OUT/'run.json').exists()
    assert shutil.disk_usage(OUT).free>12*1024**3
    state=begin()
    assert state==read(OUT/'initial.json')
    src=OUT/'source';src.mkdir()
    for f in [*HERE.iterdir(),PROJECT/'external_runner.py']:
        if f.suffix in ('.py','.js','.html'):shutil.copyfile(f,src/f.name)
    save(OUT/'run.json',dict(pid=os.getpid(),url=URL,started=time.time(),pilot=1,train=60,
         frozen={'T5':20,'T4':20},parallel=8,minutes=90,config=config,
         mapName='RO_1v1Full_FIX',opponent='BFC Trainer Rox (original, Medium)',
         seeds='Distinct engine seeds. Both bots use the same timing sampler seed per evaluation pair.'))
    checkpoint(state,0)
    seeds,hashes=sources()
    for r in read(BASE/'training.json')['results']+[read(OUT/'game01/verified.json')]:
        seeds.add(r['seed']);hashes.add(r['replay'])
    history=[];steps=[];attempt=1;failures=Counter()
    save(OUT/'exclusions.json',[])
    ui.warm()
    def delayed(n,slot,delay,state):
        if delay:time.sleep(delay)
        with board.cond:
            board.active[n]=dict(n=n,slot=slot,group=tag(slot),state='Loading',t=0)
            board.change()
        return flight(n,slot,state,board.event)
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        for start in [*range(1,61,8),*range(61,101,8)]:
            training=start<=60
            stop=min(start+8,61 if training else 101)
            assert len(history)==start-1
            board.publish('Training T5' if training else 'Frozen comparison')
            assert all(sha(f)==sha(src/f.name) for f in HERE.glob('t5_*.py'))
            assert sha(HERE/'t5_policy.js')==sha(src/'t5_policy.js')
            assert sha(BASE/'T4.wz')==config['fallback']['bot']
            batch={}
            while len(batch)<stop-start:
                pending={}
                for slot in range(start,stop):
                    if slot in batch:continue
                    attempt+=1
                    future=pool.submit(delayed,attempt,slot,len(pending)*3.5,state)
                    pending[future]=(attempt,slot)
                for f in cf.as_completed(pending):
                    i,slot=pending[f]
                    try:
                        r,seq,choices=f.result()
                        if r['seed'] in seeds or r['replay'] in hashes:raise ValueError('Duplicate engine seed or replay')
                        assert r['slot']==slot and r['label']==('T5' if training else tag(slot))
                        assert r['phase']==('train' if training else 'eval')
                    except Exception as e:
                        text=traceback.format_exc()
                        (OUT/f'failure-{i:03}.txt').write_text(text,encoding='utf8')
                        print(text[-1200:],flush=True)
                        failures[slot]+=1
                        board.skip(i,slot,str(e)[:150])
                        continue
                    seeds.add(r['seed']);hashes.add(r['replay'])
                    batch[slot]=(r,seq,choices)
                    history.append(r);save(OUT/'results.json',history)
                    board.finish(r)
                if len(batch)<stop-start:
                    if any(failures[s]>=2 for s in range(start,stop) if s not in batch) or sum(failures.values())>=8:
                        raise RuntimeError('Repeated validation failure. See failure records.')
                    ui.warm()
            games=[batch[i] for i in sorted(batch)]
            if training:
                state,report=train(state,games)
                n=stop-1
                report['through']=n
                report['checkpoint']=checkpoint(state,n)
                steps.append(report)
                save(OUT/'training.json',dict(steps=steps,results=sorted(history,key=lambda r:r['slot'])))
                with board.cond:
                    board.trained=n
                    board.updates.append(dict(n=n,heads=len(report['heads']),used=sum(d['receipts'] for d in report['heads'].values())))
                print('Checkpoint',n,board.updates[-1],flush=True)
                if n==60:
                    frozen=copy.deepcopy(state)
                    save(OUT/'frozen.json',dict(T4=config['fallback'],T5=report['checkpoint']))
            else:
                assert frozen==state==read(OUT/'checkpoints/060/state.json')
                assert sha(OUT/'checkpoints/060/T5.wz')==steps[-1]['checkpoint']['bot']
            board.publish()
    table={r['slot']:r for r in history}
    assert set(table)==set(range(1,101))
    assert {i for step in steps for i in step['games']}=={table[i]['idx'] for i in range(1,61)}
    for a in range(61,101,2):
        x,y=table[a],table[a+1]
        assert {x['label'],y['label']}=={'T4','T5'} and x['timingSeed']==y['timingSeed'] and x['seed']!=y['seed']
    assert all(sha(OUT/'replays'/f"{r['idx']}.wzrp")==r['replay'] for r in history)
    save(OUT/'finished.json',dict(ended=time.time(),accepted=100,trained=60,comparison=40,
         excluded=board.skipped,scores=board.state()['scores'],updates=len(steps)))
    board.publish('Comparison complete',end=True)

def main():
    keep=ctypes.windll.kernel32.SetThreadExecutionState
    server=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        keep(0x80000001)
        run()
    except BaseException:
        detail=traceback.format_exc()
        print(detail[-1200:],flush=True)
        (OUT/'runner-error.txt').write_text(detail,encoding='utf8')
        board.publish('Stopped · check runner-error.txt',end=True)
        if not (OUT/'started.json').exists():save(OUT/'started.json',dict(error=detail[-300:]))
    finally:
        keep(0x80000000)
    threading.Event().wait(3600*12)
if __name__=='__main__':main()
