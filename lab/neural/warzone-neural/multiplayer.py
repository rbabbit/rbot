"""The PC retains model checkpoints. Only the numeric rows for completed games come back."""
import json, subprocess, time, tempfile, math
from pathlib import Path
import version_manager as vm

ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'multiplayer'
SERVER='root@wz2100.uk'
OPTIONS=['-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=8',
         '-o','IdentitiesOnly=yes','-i',str(Path.home()/'.ssh/rbot_botmaker_ed25519')]

def invoke(args,payload=None):
    r=subprocess.run(args,input=payload,capture_output=True,timeout=90)
    if r.returncode:raise RuntimeError('VPS connection or command failed. '+r.stderr.decode(errors='replace')[-350:])
    return r

def ssh(command,source=None):
    return invoke(['ssh',*OPTIONS,SERVER,command],source)

def transfer(package,remote):
    invoke(['scp',*OPTIONS,str(package),SERVER+':'+remote])

def write(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix('.pending')
    tmp.write_text(json.dumps(data,allow_nan=False,separators=(',',':')),encoding='utf8')
    tmp.replace(path)

def read(path,default=None):
    return json.loads(path.read_text(encoding='utf8')) if path.exists() else default

def recordings():
    return {v['id']:read(vm.STORE/v['id']/'multiplayer.json') for v in vm.versions.catalog(vm.STORE)
            if v.get('mode') in ('external','combined') and (vm.STORE/v['id']/'multiplayer.json').is_file()}

def state():
    sessions=recordings()
    used={i for x in sessions.values() for i in x.get('games',[])}
    games=[dict(g,used=g['game'] in used) for g in read(CACHE/'games.json',[])]
    return dict(recordings=sessions,games=games,remote=read(CACHE/'remote.json',{}),
                auto=read(CACHE/'credit-polling.json',{'batch':0}),last=read(CACHE/'last.json',{}))

def automate(batch):
    if type(batch)!=int or batch not in (0,1,3,5,10):raise ValueError('Unsupported batch size')
    write(CACHE/'credit-polling.json',dict(batch=batch))

def cycle():
    """Never change the public bot. Each candidate has an explicit immutable parent."""
    try:
        message=sync()
        s=state()
        key=s['remote']['selected']
        batch=s['auto']['batch']
        pending=[g for g in s['games'] if g['version']==key and not g['used']]
        if batch and key in s['recordings'] and len(pending)>=batch:
            label='MP-'+key[:6]+'-'+str(max(g['game'] for g in pending))
            message=learn(key,label)
            write(CACHE/'last.json',dict(at=int(time.time()),message=message))
        elif s['last'].get('error'):
            write(CACHE/'last.json',dict(at=int(time.time()),message=message))
        return message
    except Exception as exc:
        write(CACHE/'last.json',dict(at=int(time.time()),message=str(exc),error=True))
        raise

def fetch(request):
    src=(ROOT/'mp_collector.py').read_text(encoding='utf-8-sig').split("if __name__==")[0]
    src+='\nprint(json.dumps(collect('+repr(request)+'),allow_nan=False,separators=(",",":")))\n'
    return json.loads(ssh('/usr/bin/python3 -I -',src.encode()).stdout)

def sync():
    s=state()
    request={}
    for v in vm.versions.catalog(vm.STORE):
        key=v['id']
        request[key]=dict(bot=v['bot_sha256'],policy=v['policy_sha256'],
            script=vm.versions.digest((vm.STORE/key/'rbot3.js').read_bytes()),
            collect=key in s['recordings'],known=[g['game'] for g in s['games'] if g['version']==key])
    remote=fetch(request)
    games=read(CACHE/'games.json',[])
    known={g['game'] for g in games}
    added=0
    for g in remote.pop('games'):
        i=g['game']
        if type(i)!=int or i<1 or g['version'] not in s['recordings']:raise ValueError('Unknown match or version')
        if i in known:continue
        if g['reward'] not in (-1,1) or not 2<=len(g['rows'])<=550:raise ValueError('Invalid match')
        if not any(r.get('accepted') for r in g['rows']):
            remote['unmatched']+=1
            continue
        write(CACHE/f'{i}.json',g)
        meta={k:g[k] for k in ('game','version','closed','reward')}
        roles={k:sum(r.get('roles',{}).get(k,0) for r in g['rows']) for k in ('main','scout','defend','retreat')}
        games.append(dict(meta,decisions=len(g['rows']),roles=roles,orders=sum(r['accepted'] for r in g['rows'])))
        added+=1
        known.add(i)
    write(CACHE/'games.json',games)
    write(CACHE/'remote.json',dict(remote,synced=int(time.time())))
    return f'Connected to wz2100.uk. Retrieved {added} new completed games.'

def recording(name,policy='combined'):
    return vm.create(name,policy,collect=True)+'. Upload this copy before hosting.'

def validate(rows,t=None):
    if t is None:import train_external as t
    if not 2<=len(rows)<=550:raise ValueError('Incomplete game')
    for i,r in enumerate(rows,1):
        f=r['frame']
        if (f['seq']!=i or (i==1 and not 0<=f['time']<=2000) or
            (i>1 and not 10000<=f['time']-rows[i-2]['frame']['time']<=11000) or
            f['player']!=0 or not 0<=r['accepted']<=f['units']<=500 or not 0<=f['buildings']<=5000 or
            t.command(f,r['action'])['target']!=r['target'] or not math.isfinite(r['logp'])):
            raise ValueError('Invalid multiplayer decision at '+str(i))
        if 'extra' in f:
            modern='feedback' in f
            origin=r if modern else rows[((i-1)//3)*3]
            if modern and 'routeSeq' in r:
                seq=r['routeSeq']
                if type(seq)!=int or not max(1,i-5)<=seq<=i:
                    raise ValueError('Invalid movement origin')
                origin=rows[seq-1]
                if seq<i and (rows[i-2].get('routeSeq')!=seq or origin['action'][1] not in (1,2)):
                    raise ValueError('Invalid held objective')
            expected=origin['target']
            state=origin['frame']
            minimum=math.ceil(min(150,state['capacity'])*(.20 if state['extra'][10] else .55))
            if not modern and origin['action'][1] in (1,2) and state['units']<minimum:
                expected=[expected[0],30 if state['home'][1]<state['goal'][1] else state['height']-31]
            if (r.get('actual')!=expected or
                set(r.get('roles',{}))!={'main','defend','scout','retreat'} or
                any(type(n)!=int or n<0 for n in r['roles'].values()) or
                sum(r['roles'].values())!=r['accepted']):
                raise ValueError('Role or target mismatch')
        r['obs']=t.observe(f).tolist()
    if not any(r['accepted'] for r in rows):raise ValueError('No accepted movement orders')

def train(source,games,path,mode='external',*,practice=False):
    import torch, train_external as t
    torch.set_num_threads(1)
    if mode=='combined':import train_combined as actor
    elif mode=='external':actor=t
    else:raise ValueError('Unknown multiplayer policy')
    model=actor.load_model(source)
    before=t.actor_hash(model)
    steps=model.num_timesteps
    batch=[]
    boundaries={}
    scores={}
    for g in games:
        validate(g['rows'],actor)
        batch.extend(g['rows'])
        if g['reward'] not in (-1,1) and not (practice and g['reward']==0):raise ValueError('Unknown outcome')
        boundaries[len(batch)-1]=g['reward']
        if practice and mode=='combined':
            if 'native' not in g:raise ValueError('Missing verified native score')
            scores[len(batch)-1]=g['native']
    if not batch:raise ValueError('No unused games for this version')
    t.update(model,batch,None,endings=boundaries,scores=scores)
    model.save(path)
    loaded=actor.load_model(path)
    after=t.actor_hash(loaded)
    if before==after or after!=t.actor_hash(model) or loaded.num_timesteps!=steps+len(batch):
        raise ValueError('Updated policy failed verification')
    proof=dict(before=before,after=after,decisions=len(batch))
    if scores:proof['nativeScores']=list(scores.values())
    if mode=='combined':
        proof.update(credited={name:sum(r['credit'][i] for r in batch) for i,name in enumerate(actor.NAMES)},
                     signals={k:round(sum(r.get('signals',{}).get(k,0) for r in batch),5)
                              for k in ('advance','combat','escape','buildings','home')})
    return proof

def learn(key,name):
    vm.versions.check_name(name)
    s=state()
    if key not in s['recordings']:raise ValueError('Select a multiplayer learning version')
    if any(v['name'].casefold()==name.casefold() for v in vm.versions.catalog(vm.STORE)):
        raise ValueError('Choose a new name')
    # Refit the full set from this exact behavior policy. Never treat a different
    # saved version's data as on-policy, or count the same game twice in one fit.
    if not any(m['version']==key and not m['used'] for m in s['games']):
        raise ValueError('No unused games for this version')
    games=[]
    seen=set()
    for meta in s['games']:
        if meta['version']!=key or meta['game'] in seen:continue
        seen.add(meta['game'])
        game=read(CACHE/(str(meta['game'])+'.json'))
        if any(meta[k]!=game[k] for k in ('version','reward','game','closed')):raise ValueError('Match metadata changed')
        games.append(game)
    folder=vm.STORE/key
    source=folder/'policy.zip'
    if vm.versions.digest(source.read_bytes())!=read(folder/'manifest.json')['policy_sha256']:
        raise ValueError('Parent checkpoint mismatch')
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'policy.zip'
        mode=read(folder/'manifest.json')['mode']
        lineage=train(source,games,path,mode)
        lineage.update(parent=key,games=[g['game'] for g in games],benchmark=mode=='combined')
        if s['recordings'][key].get('hold_push'):lineage['hold_push']=True
        return vm.create(name,mode,source=path,collect=True,lineage=lineage)+f' from {len(games)} games. The parent and lobby are unchanged.'
