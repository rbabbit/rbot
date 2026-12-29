"""Local, isolated frozen-controller evaluations. Results never enter the MP ledger."""
from concurrent.futures import ThreadPoolExecutor
import json,sys,uuid,zipfile,hashlib,shutil
import train_external as base
import version_manager as vm
from collections import Counter

def spar(job,opponent,model=None,parent=None):
    if opponent=='BFC':return
    if opponent=='GateHold':
        base.adapter()
        with zipfile.ZipFile(base.BASE) as z:code=z.read(base.CONTROLLER)
    elif opponent=='Version4':
        if hashlib.sha256(base.V4.read_bytes()).hexdigest()!='e5e117a325d40e3c0f798d1899c8eb09e28ab381618780b7b279ec14b8700053':
            raise ValueError('Unexpected Version4')
        with zipfile.ZipFile(base.V4) as z:code=z.read('multiplay/skirmish/rbot3.js')
    elif opponent in ('SelfPlay','Parent'):
        if model is not None:
            import train_combined
            train_combined.make_controller(model,job/'opponent.wz',collect=True)
            with zipfile.ZipFile(job/'opponent.wz') as z:code=z.read(base.CONTROLLER)
        else:
            code=(parent/'rbot3.js').read_bytes()
        # Keep opponent logs out of the controlled player's acknowledgement stream.
        code=code.replace(b'LAB_',b'OTHER_').replace(b'WZMP1@',b'OTHER@')
    else:raise ValueError('Unsupported opponent')
    (job/'opponent.js').write_bytes(code)
    (job/'opponent.json').write_text(json.dumps({'script':opponent+'.js','sha256':hashlib.sha256(code).hexdigest()}))

def engagement(logs,orders):
    # lastFired is a native timestamp. A firing change proves a shot during
    # the interval, not that a particular target took damage.
    evidence=Counter()
    evidence['attackRequests']=sum(o.get('enemy') is not None for o in orders.values())
    for line in logs:
        if line.startswith('LAB_POS@'):
            p=json.loads(line[8:])
            o=orders[p['seq'],p['id']]
            if o.get('enemy') is None:continue
            evidence['attackSamples']+=1
            if p['order']==o['kind']:evidence['stillAttacking']+=1
            if p['lastFired']>o['lastFired'] and o['time']<=p['lastFired']<=p['time']:
                evidence['firingSamples']+=1
        elif line.startswith('LAB_FOCUS@'):evidence['contactOrders']+=1
        elif line.startswith('LAB_UNIT@'):
            unit=json.loads(line.split('@',1)[1])
            evidence['unitCompletions']+=1
            if unit[3]=='Cannon4AUTOMk1':evidence['hvCompleted']+=1
        elif line.startswith('LAB_SITE@'):evidence['siteCompletions']+=1
        elif line.startswith('LAB_REGROUP@'):evidence['regroups']+=1
    return dict(evidence)

def record(job,entry,opponent,*,publish=True):
    logs=(job/'engine.log').read_text(errors='replace').splitlines()
    acks=[json.loads(s[8:]) for s in logs if s.startswith('LAB_ACK@')]
    rows=[json.loads(s[6:]) for s in (job/'rbot3.0.log').read_text().splitlines() if s.startswith('WZMP1@')]
    if not acks or len(acks)!=len(rows) or any(a['action']!=r['action'] or a['accepted']!=r['accepted'] for a,r in zip(acks,rows)):
        raise ValueError('Controller trace mismatch')
    targets=Counter(tuple(a['actual']) for a in acks)
    top,count=targets.most_common(1)[0]
    orders={(r['seq'],r['id']):r for r in [json.loads(s[10:]) for s in logs if s.startswith('LAB_ORDER@')]}
    if len(orders)!=sum(a['accepted'] for a in acks):raise ValueError('Order count mismatch')
    moved=Counter()
    for line in logs:
        if not line.startswith('LAB_POS@'):continue
        p=json.loads(line[8:])
        order=orders[p['seq'],p['id']]
        if [p['x'],p['y']]!=order['from'] and p['order']==order['kind']:moved[order['role']]+=1
    result=json.loads((job/'outcome.json').read_text())
    actor=result['players'][0]
    digest=hashlib.sha256((job/'bot.wz').read_bytes()).hexdigest()
    if digest!=entry['bot_sha256']:raise ValueError('Tested package differs')
    rec=dict(label=entry['name'],job=str(job),seconds=result['seconds'],opponent=opponent,
             script='rbot3.js',outcome={0:'timeout' if result['seconds']>=1800 else 'draw',
                1:'winner',-1:'loser'}[base.terminal_reward(result)],kills=actor['kills'],losses=actor['droidsLost'],
             sha256=digest,decisions=len(acks),destinations=len(targets),common_target=list(top),
             visits=count,accepted=len(orders),moved=dict(moved),combat=engagement(logs,orders))
    print(rec,flush=True)
    out=base.ROOT/'external_bench.jsonl'
    if publish and str(job.name) not in out.read_text():
        with out.open('a') as f:f.write(json.dumps(rec)+'\n')
    return rec

def evaluate(entry,opponent,*,job=None,publish=True):
    folder=vm.STORE/entry['id']
    job=job or base.RUNS/('external-'+uuid.uuid4().hex)
    job.mkdir()
    shutil.copyfile(folder/'bot.wz',job/'bot.wz')
    meta=json.loads((folder/'multiplayer.json').read_text())
    spar(job,opponent,parent=vm.STORE/meta.get('parent',entry['id']))
    print(job,opponent,flush=True)
    base.run(job)
    return record(job,entry,opponent,publish=publish)

if __name__=='__main__':
    entry=next(v for v in vm.versions.catalog(vm.STORE) if v['name']==sys.argv[1] and v['mode']=='combined')
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda rival:evaluate(entry,rival),sys.argv[2:] or ['BFC','GateHold','Version4','SelfPlay']))
