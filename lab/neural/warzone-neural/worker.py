"""Run successive research-policy matches, checkpointing after each match."""
import subprocess
import sys
import time
from pathlib import Path

def run_loop(root, run=subprocess.run, limit=None, pause=time.sleep, mode="research"):
    if mode not in ("research", "economy", "management", "navigation", "cannon", "external", "combined"):
        raise ValueError("Unknown training mode")
    completed = 0
    while not (root / "stop").exists() and (limit is None or completed < limit):
        result = run([sys.executable, "-u", str(root / ("train_" + mode + ".py"))], cwd=root)
        if result.returncode:
            print("Training stopped after an error. See the log.", flush=True)
            return result.returncode
        completed += 1
        print("Checkpoint saved. Ready for the next match.", flush=True)
        if not (root / "stop").exists() and (limit is None or completed < limit):
            pause(1)
    print("Stopped after the last completed match.", flush=True)
    return 0

def checkpoint_batch(records):
    """Preserve the local run and queue one matched panel for the whole batch."""
    import json, torch
    import version_manager as vm
    import train_combined as agent
    import multiplayer as mp
    import lab_status
    torch.set_num_threads(1)
    jobs=[lab_status.safe_job(r['job']) for r in records]
    if not jobs or any(not j for j in jobs):raise ValueError('Invalid local games')
    if any(a['actor_after']!=b['actor_before'] for a,b in zip(records,records[1:])):
        raise ValueError('Discontinuous local training history')
    first,last=jobs[0]/'before.zip',jobs[-1]/'after.zip'
    old=agent.load_model(first)
    model=agent.load_model(last)
    before,after=agent.base.actor_hash(old),agent.base.actor_hash(model)
    if (before!=records[0]['actor_before'] or after!=records[-1]['actor_after'] or
        model.num_timesteps-old.num_timesteps!=sum(r['decisions'] for r in records)):
        raise ValueError('Local actor verification failed')
    def snapshot(path,label,meta):
        vm.create(label,'combined',source=path,collect=True,lineage=meta)
        return next(x['id'] for x in vm.versions.catalog(vm.STORE) if x['name']==label)
    tag=jobs[-1].name[-10:]
    if not old.num_timesteps:
        snapshot(last,'Initial-'+tag,{'source':'combined','localActor':after})
        print('First trained checkpoint saved. A previous trained model is required for comparison.')
        return
    parent=next((k for k,v in mp.recordings().items() if v.get('localActor')==before),None)
    if not parent:
        parent=snapshot(first,'Before-'+tag,{'source':'combined','localActor':before})
    counts=dict.fromkeys(agent.NAMES,0)
    for job in jobs:
        for line in (job/'experience.jsonl').read_text().splitlines():
            for head,used in zip(agent.NAMES,json.loads(line)['credit']):
                counts[head]+=int(used)
    name='Local-'+str(model.num_timesteps)+'-'+tag
    snapshot(last,name,dict(parent=parent,localActor=after,before=before,after=after,
        benchmark=not (agent.ROOT/'stop').exists(),games=[],practice=[j.name for j in jobs],
        credited=counts,decisions=model.num_timesteps-old.num_timesteps))
    print('Local batch saved as',name,flush=True)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "research"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    if limit not in (0, 1, 5, 10):
        raise ValueError("Unsupported match limit")
    root=Path(__file__).resolve().parent
    log=root/'combined_results.jsonl'
    offset=log.stat().st_size if mode=='combined' and log.exists() else 0
    status=run_loop(root, limit=limit or None, mode=mode)
    if mode=='combined' and not status and log.exists():
        import json
        with log.open('rb') as stream:
            stream.seek(offset)
            records=[json.loads(line) for line in stream if line.strip()]
        if records:checkpoint_batch(records)
    sys.exit(status)
