"""Evaluate frozen controllers against the same BFC fixture without training."""
import hashlib
import json
import shutil
import sys
import uuid
from pathlib import Path
from train_research import run_engine
from train_external import ROOT, RUNS, BASE, V4

def objectives(log):
    acks=[json.loads(line[8:]) for line in log.splitlines() if line.startswith('LAB_ACK@')]
    if not acks:return {}
    from collections import Counter
    targets=Counter(tuple(a['target']) for a in acks)
    top,count=targets.most_common(1)[0]
    return dict(decisions=len(acks),destinations=len(targets),common_target=list(top),visits=count,
                accepted=sum(a['accepted'] for a in acks))

def bench(label, bot):
    if label=='Version4' and hashlib.sha256(bot.read_bytes()).hexdigest()!='e5e117a325d40e3c0f798d1899c8eb09e28ab381618780b7b279ec14b8700053':
        raise ValueError('Version4 mismatch')
    job=RUNS/('bench-'+uuid.uuid4().hex)
    job.mkdir()
    shutil.copyfile(bot,job/'bot.wz')
    print('Testing',label,job,flush=True)
    run_engine(job)
    log=(job/'engine.log').read_text(encoding='utf-8',errors='replace')
    report=json.JSONDecoder().raw_decode(log.split('__REPORTextended__')[-1])[0]
    p,q=report['playerData'][:2]
    row=dict(**objectives(log),label=label,job=str(job),seconds=report['gameTime']//1000,opponent=q['ai']['scriptName'],
             script=p['ai']['scriptName'],outcome=p['usertype'],kills=p['kills'],losses=p['droidsLost'],
             sha256=hashlib.sha256((job/'bot.wz').read_bytes()).hexdigest())
    print(row,flush=True)
    with (ROOT/'external_bench.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')

if __name__=='__main__':
    for label in sys.argv[1:]:
        if label=='Version4': bench(label,V4)
        elif label=='Original': bench(label,BASE)
        elif label.startswith('snapshot='):
            import version_manager as vm
            name=label.split('=',1)[1]
            manifest=next(r for r in vm.versions.catalog(vm.STORE) if r['name']==name)
            path=vm.STORE/manifest['id']/'bot.wz'
            if hashlib.sha256(path.read_bytes()).hexdigest()!=manifest['bot_sha256']:
                raise ValueError('Snapshot mismatch')
            bench(name,path)
        else: raise ValueError(label)
