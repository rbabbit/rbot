"""Recheck an exported external policy against local match logs and the Lab downloads."""
from pathlib import Path
from urllib.request import urlopen
import json
import sys
import numpy as np
import torch

import train_external as t
import version_manager as vm
from test_external import check_agreement

def verify(name):
    torch.set_num_threads(1)
    entry=next(v for v in vm.versions.catalog(vm.STORE) if v['name']==name and v['mode']=='external')
    folder=vm.STORE/entry['id']
    m,script,_,policy,bot=vm.versions.unpack((folder/'package.wzversion').read_bytes())
    if entry!=m or policy!=(folder/'policy.zip').read_bytes() or bot!=(folder/'bot.wz').read_bytes():
        raise ValueError('Installed files differ from export')
    actor=t.load_model(folder/'policy.zip')
    frames=[]
    report=[]
    previous=None
    for line in (t.ROOT/'external_results.jsonl').read_text().splitlines():
        proof=json.loads(line)
        if proof['timesteps']>m['timesteps']:break
        job=Path(proof['job'])
        rows,result,stats=t.trace(job)
        assert all(stats[k]==proof[k] for k in stats)
        before=t.load_model(job/'before.zip')
        after=t.load_model(job/'after.zip')
        assert t.actor_hash(before)==proof['actor_before'] and t.actor_hash(after)==proof['actor_after']
        assert previous is None or previous==proof['actor_before']
        assert before.num_timesteps+len(rows)==after.num_timesteps==proof['timesteps']
        previous=proof['actor_after']
        frames.extend(r['frame'] for r in rows)
        inputs=np.stack([t.observe(r['frame']) for r in rows])
        np.testing.assert_array_equal(inputs,np.array([r['obs'] for r in rows]))
        def predict(model):return model.predict(inputs,deterministic=True)[0]
        changed=int(np.any(predict(before)!=predict(after),axis=1).sum())
        for endpoint,filename in [('proof','proof.json'),('replay','match.wzrp')]:
            with urlopen('http://127.0.0.1:11625/'+endpoint+'/'+job.name,timeout=10) as response:
                data=response.read()
                if endpoint=='proof':
                    assert json.loads(data)==proof==json.loads((job/filename).read_text())
                else: assert data==(job/filename).read_bytes()
        report.append(dict(job=job.name,decisions=len(rows),changed_argmax=changed,**result))
    assert previous==t.actor_hash(actor)
    n=check_agreement(actor,script.decode('utf-8'),frames)
    summary=dict(snapshot=m,verified_matches=report,export_agreement=n)
    print(json.dumps(summary,indent=2))
    (t.ROOT/(m['id']+'-verification.json')).write_text(json.dumps(summary,indent=2))
if __name__=='__main__':
    verify(sys.argv[1])
