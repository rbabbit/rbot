"""Read-only verification of a running local practice session."""
import hashlib,json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DIR=ROOT/'bfc-714'
def read(path):
    return json.loads(path.read_text(encoding='utf8'))
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def movement(r):
    job=Path(r['job'])
    assert digest(job/'bot.wz')==r['sha256'] and r['opponent']=='BFC'
    assert not (job/'opponent.json').exists()
    rows=[json.loads(line[6:]) for line in (job/'rbot3.0.log').read_text().splitlines() if line.startswith('WZMP1@')]
    assert len(rows)==r['decisions']
    seq={x['frame']['seq']:x for x in rows}
    pushed={}
    stats=collections.Counter()
    for l in (job/'engine.log').read_text(errors='replace').splitlines():
        if not l.startswith('LAB_ORDER@'):continue
        order=json.loads(l[10:])
        i=order['seq']
        key=order['id']
        if order['role']!='main':continue
        m=seq[seq[i].get('routeSeq',i)]['action'][1]
        if m in (1,2) and i<len(rows):
            pushed[key]=i
            stats['advance']+=1
        if m not in (1,2) and pushed.get(key)==i-1:
            stats['reverse']+=1
    stats.update(games=1,wins=int(r['outcome']=='winner'),kills=r['kills'],lost=r['losses'])
    return stats

def audit():
    s=read(DIR/'practice.json')
    print(s['state'],s['message'],s['errors'])
    previous=None
    for u in s['updates']:
        assert previous is None or u['before']==previous
        assert u['before']!=u['after']
        previous=u['after']
        print(u['name'],u['n'],u['steps'],u['changed'],u['states'],previous[:10])
    active=collections.Counter()
    for row in s['active']:
        job=Path('C:/llama/wz-runs')/row['job']
        assert digest(job/'bot.wz')==s[row['side']]['bot_sha256']
        assert not (job/'opponent.json').exists()
        if row['decisions']>0:active[row['side']]+=1
    print('Active with acknowledgements',active)
    groups=collections.defaultdict(collections.Counter)
    for r in read(DIR/'practice-start.json')['probe']:
        groups['held-out original']+=movement(r)
    for r in s['results']:
        groups[str(r['round'])+' '+r['side']]+=movement(r)
    for key,stats in groups.items():
        print(key,dict(stats),'reversal rate %.1f%%'%(100*stats['reverse']/max(1,stats['advance'])))
    for i,u in enumerate(s['updates'][1:],1):
        entry=next(m for p in (ROOT/'bot-versions').glob('*/manifest.json') if (m:=read(p))['name']==u['name'])
        folder=ROOT/'bot-versions'/entry['id']
        lineage=read(folder/'multiplayer.json')
        assert digest(folder/'bot.wz')==u['sha256']
        assert digest(folder/'policy.zip')==entry['policy_sha256']
        jobs={Path(r['job']).name for r in s['results'] if r['side']=='candidate' and r['round']==i}
        assert jobs==set(lineage['practice']) and len(jobs)==8
        print('Verified training inputs',i,len(jobs))
if __name__=='__main__':audit()
