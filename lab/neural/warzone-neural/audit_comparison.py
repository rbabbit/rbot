"""Read-only cross-check of a finished Compare report with Warzone logs and PyTorch."""
import hashlib
import json
import sys
import numpy as np
import torch
import compare
import lab_status
import multiplayer
import train_combined as actor

def check(report_id):
    r=compare.previous(report_id)
    if not r or r['state']!='finished':raise ValueError('A completed report is required')
    models=[compare.verified(v) for v in r['versions']]
    observations=[]
    games=[]
    for trial in r['trials']:
        job=lab_status.safe_job(str(lab_status.RUNS/trial['job']))
        version=r['versions'][trial['side']]
        if hashlib.sha256((job/'bot.wz').read_bytes()).hexdigest()!=version['bot_sha256']:
            raise ValueError('Game used an unexpected package')
        body=(job/'match.wzrp').read_bytes()
        if not body.startswith(b'WZrp') or len(body)<100:raise ValueError('Missing Warzone replay')
        outcome=json.loads((job/'outcome.json').read_text())
        result={1:'winner',-1:'loser',0:'timeout' if outcome['seconds']>=1800 else 'draw'}[actor.base.terminal_reward(outcome)]
        rows=[json.loads(l[6:]) for l in (job/'rbot3.0.log').read_text().splitlines() if l.startswith('WZMP1@')]
        multiplayer.validate(rows,actor)
        if result!=trial['outcome'] or len(rows)!=trial['decisions'] or outcome['players'][0]['position']!=0:
            raise ValueError('Match details differ')
        x=torch.tensor([v['obs'] for v in rows])
        with torch.no_grad():
            logp=models[trial['side']].policy.evaluate_actions(x,torch.tensor([v['action'] for v in rows]))[1]
            torch.testing.assert_close(logp,torch.tensor([v['logp'] for v in rows]),rtol=1e-5,atol=1e-5)
        lines=(job/'engine.log').read_text(errors='replace').splitlines()
        orders={(o['seq'],o['id']):o for line in lines if line.startswith('LAB_ORDER@') for o in [json.loads(line[10:])]}
        if len(orders)!=sum(row['accepted'] for row in rows):raise ValueError('Accepted order mismatch')
        moved=0
        for line in lines:
            if not line.startswith('LAB_POS@'):continue
            pos=json.loads(line[8:])
            sent=orders[pos['seq'],pos['id']]
            moved+=int([pos['x'],pos['y']]!=sent['from'] and pos['order']==sent['kind'])
        observations.extend(x.numpy())
        games.append(dict(bot=version['name'],opponent=trial['opponent'],outcome=result,
                     seconds=outcome['seconds'],orders=len(orders),observed_movement=moved))
    inp=np.stack(observations)
    a,b=[m.predict(inp,deterministic=True)[0] for m in models]
    counts=dict(zip(actor.NAMES,(a!=b).sum(0).tolist()))
    difference=int((a!=b).any(1).sum())
    if len(inp)!=r['offline']['states'] or difference!=r['offline']['changed'] or counts!=r['offline']['heads']:
        raise ValueError('Preference counts differ')
    return dict(report=r['id'],matches=games,changed=difference,states=len(inp),heads=counts,
        retained=r.get('retained'),changed_leader=r.get('promoted'))

if __name__=='__main__':
    torch.set_num_threads(1)
    for key in sys.argv[1:]:
        print(json.dumps(check(key),indent=2))
