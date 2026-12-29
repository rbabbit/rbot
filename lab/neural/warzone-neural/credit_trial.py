"""Run the corrected controller with a frozen source, then train a separate child."""
import json,sys
from concurrent.futures import ThreadPoolExecutor
import arena, version_manager as vm, multiplayer as mp, train_combined as agent
import torch
torch.set_num_threads(1)
def entry(name):
    return next(v for v in vm.versions.catalog(vm.STORE) if v['name']==name)
def play(name,src):
    vm.create(name,'combined',source=vm.STORE/entry(src)['id']/'policy.zip',collect=True)
    v=entry(name)
    with ThreadPoolExecutor(2) as pool:
        results=list(pool.map(lambda rival:arena.evaluate(v,rival),['BFC','GateHold']))
    mp.write(vm.STORE/v['id']/'practice.json',results)
def fit(name,src):
    import tempfile
    from pathlib import Path
    v=entry(src)
    root=vm.STORE/v['id']
    trials=mp.read(root/'practice.json')
    games=[]
    for t in trials:
        job=Path(t['job'])
        assert (job/'bot.wz').read_bytes()==(root/'bot.wz').read_bytes()
        rows=[json.loads(s[6:]) for s in (job/'rbot3.0.log').read_text().splitlines() if s.startswith('WZMP1@')]
        assert len(rows)==t['decisions']
        print(t['opponent'],t['outcome'],rows[-1]['frame']['feedback'])
        games.append(dict(rows=rows,reward=agent.base.terminal_reward(mp.read(job/'outcome.json'))))
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'child.zip'
        record=mp.train(root/'policy.zip',games,path,'combined',practice=True)
        record.update(parent=v['id'],games=[],practice=[Path(t['job']).name for t in trials],benchmark=True)
        print(record)
        print(vm.create(name,'combined',source=path,collect=True,lineage=record))
if __name__=='__main__':
    {'play':play,'fit':fit}[sys.argv[1]](*sys.argv[2:])
