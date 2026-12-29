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
            if v.get('mode')=='external' and (vm.STORE/v['id']/'multiplayer.json').is_file()}

def state():
    sessions=recordings()
    used={i for x in sessions.values() for i in x.get('games',[])}
    games=[dict(g,used=g['game'] in used) for g in read(CACHE/'games.json',[])]
    return dict(recordings=sessions,games=games,remote=read(CACHE/'remote.json',{}))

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
        write(CACHE/f'{i}.json',g)
        meta={k:g[k] for k in ('game','version','closed','reward')}
        games.append(dict(meta,decisions=len(g['rows'])))
        added+=1
        known.add(i)
    write(CACHE/'games.json',games)
    write(CACHE/'remote.json',dict(remote,synced=int(time.time())))
    return f'Connected to wz2100.uk. Retrieved {added} new completed games.'

def recording(name):
    return vm.create(name,'external',collect=True)+'. Upload this copy before hosting.'

def validate(rows):
    import train_external as t
    if not 2<=len(rows)<=550:raise ValueError('Incomplete game')
    for i,r in enumerate(rows,1):
        f=r['frame']
        if (f['seq']!=i or (i==1 and not 0<=f['time']<=2000) or
            (i>1 and not 10000<=f['time']-rows[i-2]['frame']['time']<=11000) or
            f['player']!=0 or not 0<=r['accepted']<=f['units']<=500 or not 0<=f['buildings']<=5000 or
            t.command(f,r['action'])['target']!=r['target'] or not math.isfinite(r['logp'])):
            raise ValueError('Invalid multiplayer decision at '+str(i))
        r['obs']=t.observe(f).tolist()
    if not any(r['accepted'] for r in rows):raise ValueError('No accepted movement orders')

def train(source,games,path):
    import torch, train_external as t
    torch.set_num_threads(1)
    model=t.load_model(source)
    before=t.actor_hash(model)
    steps=model.num_timesteps
    batch=[]
    boundaries={}
    for g in games:
        validate(g['rows'])
        batch.extend(g['rows'])
        if g['reward'] not in (-1,1):raise ValueError('Unknown outcome')
        boundaries[len(batch)-1]=g['reward']
    if not batch:raise ValueError('No unused games for this version')
    t.update(model,batch,None,endings=boundaries)
    model.save(path)
    loaded=t.load_model(path)
    after=t.actor_hash(loaded)
    if before==after or after!=t.actor_hash(model) or loaded.num_timesteps!=steps+len(batch):
        raise ValueError('Updated policy failed verification')
    return dict(before=before,after=after,decisions=len(batch))

def learn(key,name):
    vm.versions.check_name(name)
    s=state()
    if key not in s['recordings']:raise ValueError('Select a multiplayer learning version')
    if any(v['name'].casefold()==name.casefold() for v in vm.versions.catalog(vm.STORE)):
        raise ValueError('Choose a new name')
    games=[]
    for meta in s['games']:
        if meta['used'] or meta['version']!=key:continue
        game=read(CACHE/(str(meta['game'])+'.json'))
        if any(meta[k]!=game[k] for k in ('version','reward','game','closed')):raise ValueError('Match metadata changed')
        games.append(game)
    folder=vm.STORE/key
    source=folder/'policy.zip'
    if vm.versions.digest(source.read_bytes())!=read(folder/'manifest.json')['policy_sha256']:
        raise ValueError('Parent checkpoint mismatch')
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'policy.zip'
        lineage=train(source,games,path)
        lineage.update(parent=key,games=[g['game'] for g in games])
        return vm.create(name,'external',source=path,collect=True,lineage=lineage)+f' from {len(games)} games. The parent and lobby are unchanged.'
