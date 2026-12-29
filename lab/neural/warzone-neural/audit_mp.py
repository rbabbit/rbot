"""Summarise real, closed VPS training games and verify parent/child networks on the same inputs."""
import json,sys,copy,hashlib
from pathlib import Path
import numpy as np
import torch
import multiplayer as mp
import version_manager as vm
import train_combined as actor
import train_external as base

def audit(game):
    torch.set_num_threads(1)
    state=mp.state()
    game=int(game)
    meta=next(m for m in state['games'] if m['game']==game)
    parent=meta['version']
    child,record=next((k,v) for k,v in state['recordings'].items() if game in v.get('games',[]))
    assert record['parent']==parent
    item=mp.read(mp.CACHE/(str(game)+'.json'))
    assert all(meta[k]==item[k] for k in ('game','version','reward','closed'))
    rows=copy.deepcopy(item['rows'])
    mp.validate(rows,actor)
    versions=[]
    for key,digest in [(parent,record['before']),(child,record['after'])]:
        root=vm.STORE/key
        manifest,code,_,ckpt,bot=vm.versions.unpack((root/'package.wzversion').read_bytes())
        assert manifest['id']==key and manifest['mode']=='combined'
        assert code==(root/'rbot3.js').read_bytes() and ckpt==(root/'policy.zip').read_bytes()
        model=actor.load_model(root/'policy.zip')
        assert base.actor_hash(model)==digest
        versions.append((model,manifest))
    (old,m1),(new,m2)=versions
    assert new.num_timesteps-old.num_timesteps==record['decisions'] and record['before']!=record['after']
    x=torch.tensor([r['obs'] for r in rows])
    with torch.no_grad():
        probs=old.policy.evaluate_actions(x,torch.tensor([r['action'] for r in rows]))[1]
        errors=(probs-torch.tensor([r['logp'] for r in rows])).abs()
        if errors.max().item()>0.0001:raise ValueError('Logged probability mismatch')
        before=old.policy.get_distribution(x).distribution
        after=new.policy.get_distribution(x).distribution
        shifts=[(a.probs-b.probs).abs().max().item() for a,b in zip(before,after)]
        actions_before=old.predict(x.numpy(),deterministic=True)[0]
        actions_after=new.predict(x.numpy(),deterministic=True)[0]
    changed=np.any(actions_before!=actions_after,axis=1)
    return dict(game=game,lobby_outcome='win' if item['reward']==1 else 'loss',
                game_seconds_at_last_decision=rows[-1]['frame']['time']//1000,
                version=m1['name'],candidate=m2['name'],games_in_update=record['games'],
                decisions=len(rows),accepted_orders=sum(r['accepted'] for r in rows),
                roles=meta.get('roles'),before_steps=old.num_timesteps,after_steps=new.num_timesteps,
                parent_actor=record['before'],new_actor=record['after'],
                max_log_probability_error=float(errors.max()),changed_greedy_choices=int(changed.sum()),
                max_probability_change_by_head=dict(zip(actor.NAMES,shifts)))

if __name__=='__main__':
    game=sys.argv[1]
    result=audit(game)
    text=json.dumps(result,indent=2)
    print(text)
    (mp.CACHE/('verified-'+str(result['game'])+'.json')).write_text(text)
