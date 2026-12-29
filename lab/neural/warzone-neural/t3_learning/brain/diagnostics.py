"""Use the exact JS projections and a fixed validation split. No extra games."""
import numpy as np
from data import ar,ROOT,BASE,save,HORIZON,HERE
from pathlib import Path
from zipfile import ZipFile
import json
def compare(label,previous):
    arch=ROOT/'archive'
    model=ar.read(ROOT/label/'model.json')
    assert model['params']==ar.read(BASE)['params']
    with ZipFile(ROOT/label/'bot.wz') as z:
        js=z.read('multiplay/skirmish/rbot3.js').decode()
        assert json.loads(js.split('=',1)[1].split(';\n',1)[0])==model
        assert js.split(';\n',1)[1]=='\n'.join((HERE/name).read_text() for name in ['perception.js','policy.js','native.js'])
    data=ar.read(arch/'samples.json')
    hold=set(ar.read(arch/'evidence.json')['holdout'])
    brain=model['brain']
    ck=ar.read(ROOT/label/'checkpoint.json')
    parent=ar.read(ROOT/previous/'checkpoint.json')
    assert hold.isdisjoint(ck['games']) and set(parent['games'])<set(ck['games'])
    results=dict(training_matches=len(ck['games']),previous_matches=len(parent['games']),validation_matches=len(hold),
                 parent_sha=ar.sha(ROOT/previous/'bot.wz'),package_sha=ar.sha(ROOT/label/'bot.wz'),heads={})
    rng=np.random.default_rng(4512)
    for h in HORIZON:
        p=brain[h]
        rows=[r for r in data if r[2]==h and r[0] in hold]
        if h=='plan':
            a=np.array([r[3] for r in rows])
            ids=((a[:,None]-np.array(brain['plans']))**2).sum(-1).argmin(1)
        else:
            ids=np.array([model['heads'][h].index(r[3])-1 for r in rows])
        x=np.array([r[4] for r in rows])
        y=np.array([r[5] for r in rows])
        def evaluate(x,idx):
            latent=np.clip((x-p['mean'])/p['scale'],-4,4)@np.array(p['encoder']).T+p['bias']
            return (np.tanh(latent+np.array(p['proj'])[idx])@np.array(p['out']).T+p['offset'])*p['units']+p['center']
        forecasts=evaluate(x,ids)
        rmse=np.sqrt(np.mean((forecasts-y)**2,axis=0))
        assert np.allclose(rmse,ar.read(ROOT/label/'metrics.json')[h]['rmse'],atol=.0001)
        # Action sensitivity diagnostic. These swaps may be illegal in game and are
        # deliberately never sent to the engine. They do not estimate causal effects.
        permuted=np.mean([np.mean((evaluate(x,rng.permutation(ids))-y)**2,axis=0) for _ in range(12)],axis=0)**.5
        changed=np.concatenate([(np.array(v)-np.array(parent['heads'][h]['net'][k])).flatten()
                               for k,v in ck['heads'][h]['net'].items()])
        assert np.linalg.norm(changed)>0
        results['heads'][h]=dict(rmse=rmse.tolist(),shuffled_rmse=permuted.tolist(),forecast_parameter_change=float(np.linalg.norm(changed)))
    save(ROOT/label/'diagnostics.json',results)
    print(results)
if __name__=='__main__':compare('candidate','initial')