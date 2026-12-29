"""Dry-run the actual resume and failure handling without starting a single engine."""
import timing_run as tr
from unittest.mock import patch
from pathlib import Path
import tempfile,contextlib,io,sys,shutil

def test():
    recovered=tr.recover()
    config,state,history,steps,excluded,batch,seeds,hashes,prev=recovered
    assert [r['idx'] for r,s in batch]==[17,18,19,20,21,22,24] and prev==24
    assert [e['idx'] for e in excluded]==[23]
    golden,delta=tr.record_training(state,steps,list(batch))
    assert delta['through']==23 and golden['step']==12 and delta['decisions']==719
    kept=list(steps)
    failed={23,29,98,250,503}
    with tempfile.TemporaryDirectory(prefix='timing-verification-') as tmp:
        temp=Path(tmp)
        for name in ['training.json','run.json','progress.json','Progress.html','runner-error.txt']:
            shutil.copyfile(tr.OUT/name,temp/name)
        for n in tr.MARKS[:1]:
            shutil.copytree(tr.OUT/f'checkpoints/{n:03}',temp/f'checkpoints/{n:03}')
        def simulate(i,net,through):
            assert through>=23 and i>24
            (temp/f'game{i:02}').mkdir()
            if i in failed:raise RuntimeError('simulated invalid attempt')
            return dict(idx=i,trainedThrough=through,seconds=400,kills=1,lost=2,outcome=-1,actions={},firstAttack=None,seed=-i,replay=str(i)),[]
        def learn(st,steps,rows):
            if len(steps)==len(kept):
                assert st==state
                return golden,delta
            ids=[r['idx'] for r,seq in rows]
            assert 2<=len(ids)<=8 and not failed.intersection(ids)
            assert all(r['trainedThrough']==steps[-1]['through'] for r,seq in rows)
            return st,dict(through=steps[-1]['through']+len(rows),eligible=ids,probabilityChange=.1)
        original_checkpoint=tr.checkpoint
        def save_point(st,n):
            if n==23:
                original_checkpoint(st,n)
                assert tr.read(temp/'checkpoints/023/state.json')==golden
            else:
                path=temp/f'checkpoints/{n:03}'
                path.mkdir()
                tr.save(path/'identity.json',dict(through=n))
        class Instant:
            @staticmethod
            def sleep(seconds):pass
            @staticmethod
            def time():return 0
        with patch.multiple(tr,OUT=temp,board=tr.Board(),warm=lambda:None,validate_config=lambda _:None,
                recover=lambda:recovered,flight=simulate,record_training=learn,time=Instant,checkpoint=save_point),\
             patch.object(sys,'argv',['dry','--resume']),contextlib.redirect_stdout(io.StringIO()):
            tr.run()
        report=tr.read(temp/'finished.json')
        log=tr.read(temp/'training.json')
        ids=[i for step in log['steps'] for i in step['eligible']]
        assert report['attempts']==505 and report['games']==report['accepted']==500 and set(report['excluded'])==failed
        assert len(ids)==len(set(ids))==500 and set(ids)==set(range(1,506))-failed
        assert all(any(v['through']==n for v in log['steps']) for n in [23,100,250,500])
        assert log['steps'][:2]==kept
        print('Dry run passed. Real recovered decisions',delta['decisions'],'mock final excluded',report['excluded'],'eligible',len(ids))
if __name__=='__main__':test()
