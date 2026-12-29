"""BFC local practice. Every checkpoint is a separate immutable Lab version."""
import json,hashlib,tempfile,time
from pathlib import Path
import torch
import train_combined as agent
import version_manager as vm
import multiplayer as mp
import bfc_until_win as b
import compare,lab_status,credit

def checked_game(entry,r):
    job=lab_status.safe_job(r['job'])
    if not job or hashlib.sha256((job/'bot.wz').read_bytes()).hexdigest()!=entry['bot_sha256']:
        raise ValueError('Incorrect game package')
    b.confirm(job,r,entry['bot_sha256'])
    result=mp.read(job/'outcome.json')
    reward=agent.base.terminal_reward(result)
    if reward!={'winner':1,'loser':-1,'draw':0,'timeout':0}[r['outcome']]:
        raise ValueError('Outcome conflict')
    rows=[json.loads(l[6:]) for l in (job/'rbot3.0.log').read_text().splitlines() if l.startswith('WZMP1@')]
    if len(rows)!=r['decisions'] or sum(x['accepted'] for x in rows)!=r['accepted']:
        raise ValueError('Incomplete trace')
    held=mp.read(vm.STORE/entry['id']/'multiplayer.json').get('hold_push',False)
    if any(('routeSeq' in x)!=held for x in rows):
        raise ValueError('Missing movement evidence')
    score=credit.native_score(job,result)
    if score['kills']!=r['kills'] or score['droidsLost']!=r['losses']:
        raise ValueError('Incorrect native counters')
    return dict(rows=rows,reward=reward,native=score)

def publish(name,policy,meta):
    vm.create(name,'combined',source=policy,collect=True,lineage=dict(
        meta,benchmark=False,games=[],hold_push=True,opponent='BFC'))
    return next(v for v in vm.versions.catalog(vm.STORE) if v['name']==name)

def fit(entry,results,probe,name):
    if not results or len({r['job'] for r in results})!=len(results):
        raise ValueError('Missing or repeated game')
    parent=compare.verified(entry)
    games=[checked_game(entry,r) for r in results]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'policy.zip'
        meta=mp.train(vm.STORE/entry['id']/'policy.zip',games,path,'combined',practice=True)
        model=agent.load_model(path)
        meta.update(parent=entry['id'],practice=[Path(r['job']).name for r in results],
                    probe=compare.compare_states([parent,model],probe))
        new=publish(name,path,meta)
    if (agent.base.actor_hash(compare.verified(new))!=meta['after'] or
        new['timesteps']!=entry['timesteps']+meta['decisions'] or new['bot_sha256']==entry['bot_sha256']):
        raise ValueError('Published weights or timestep mismatch')
    print(name,meta['before'],meta['after'],meta['decisions'],meta['probe']['changed'],flush=True)
    return new,dict(name=name,parent=entry['name'],n=len(games),steps=meta['decisions'],
        before=meta['before'],after=meta['after'],changed=meta['probe']['changed'],states=len(probe),
        heads=meta['probe']['heads'],sha256=new['bot_sha256'])

def probe_frames(baseline,rows):
    return [x['frame'] for r in rows for x in checked_game(baseline,r)['rows']]

def prepare():
    torch.set_num_threads(1)
    s=mp.read(b.STATUS)
    if s['state']!='stopped' or b.STOP.read_text().strip()!='training-handoff' or s['wins']:
        raise ValueError('Waiting for previous run to stop')
    path=b.DIR/'practice-start.json'
    if path.exists():raise ValueError('Already prepared')
    if s['deadline']<=time.time():raise ValueError('Expired')
    original=compare.available()[0][b.KEY]
    compare.verified(original)
    if original['bot_sha256']!=b.HASH:raise ValueError('Wrong original')
    records=[json.loads(line) for line in (b.DIR/'matches.jsonl').read_text().splitlines()]
    rows=[r for r in records if r.get('batch')==s['started']]
    if len(rows)!=s['batch_games'] or len(rows)<=12 or len(set(r['job'] for r in rows))!=len(rows):
        raise ValueError('Incomplete source batch')
    probe=probe_frames(original,rows[:12])
    tag='BFC-'+str(int(s['started']))
    new,proof=fit(original,rows[12:],probe,tag+'-01')
    control=publish(tag+'-00',vm.STORE/b.KEY/'policy.zip',dict(source='combined',reference=b.KEY))
    if (control['policy_sha256']!=original['policy_sha256'] or
        agent.base.actor_hash(compare.verified(control))!=proof['before']):
        raise ValueError('Control checkpoint changed')
    mp.write(path,dict(started=s['started'],deadline=s['deadline'],baseline=original,
        count=len(rows),probe=rows[:12],control=control,candidate=new,proof=proof,tag=tag))

if __name__=='__main__':prepare()
