"""Reconcile the T3 source games and fresh T4 evaluations with native evidence."""
from t4_run import *
from crown_report import inspect_game
import csv, statistics

def write_csv(name,rows):
    with (T4/name).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,list(rows[0]))
        writer.writeheader();writer.writerows(rows)

def trace(i,new,T4=T4):
    folder=(T4 if new else SERIES)/f'game{i:02d}'
    r=read(folder/'native.json')
    script_name='t4.js' if new else 'rbot3.js'
    path=Path(r['job'])
    assert sha(path/'bot.wz')==r['bot']==(sha(T4/'T4.wz') if new else PIN)
    assert r['opponent_js']==sha(SK/'bfc_trainer.js')
    assert r['replay']==sha((T4 if new else SERIES)/f'replays/Game-{i:02d}.wzrp')
    log=path/(Path(script_name).stem+'.0.log')
    f=frames_for(r,script_name)
    a=read(folder/'row.json')
    if not new:
        check=verify_native(dict(r,audit=audit(r)),True)
        assert check['seed']==a['seed'] and check['kills']==r['kills']
    assert a['replay']==r['replay']
    engine=(path/'engine.log').read_text(errors='replace')
    assert 'Version: 4.7.0' in engine
    events=load_frames(log,'TACTIC')
    launch=[(t,k) for t,k in events if k.startswith(('COUNTER ','ADVANCE ','POLICY_ADVANCE ','RBOT PUSH '))]
    if not new:assert len(launch)==1
    research={k:t for t,k in load_frames(log,'FINISHED')}
    b=load_frames(log,'BUILT')
    start=launch[0][0] if launch else 0
    def obs(delay):
        t=start+delay*1000
        if not start or t>f[-1][0]:return [None]*9
        return f[(t-f[0][0])//500][4]
    def milestones(name):
        t=research.get(name)
        return round(t/1000,1) if t else None
    def count(key):
        return sum(v[0]<=start and bool(v[3]) and v[3][0]==key for v in b)
    n=read(folder/'evidence.json')['milestones']['RailGun1Mk1']
    eng=read(folder/'engineering.json')['summary']
    picked=[k for t,k in events if k.startswith('LEARN ')]
    tempo=dict(game=i,seed=a['seed'],result=a['result'],seconds=r['seconds'],colour=a['t4' if new else 't3'],
        bfc=a['bfc'],pushSec=start/1000 if start else None,launch=launch[0][1] if launch else 'Held',waves=len(launch),
        regroup=len(load_frames(log,'REGROUP')),rallied=len(load_frames(log,'RALLIED')),
        launchTanksHPV=count('Cannon4AUTOMk1'),launchTanksAssault=count('Cannon5VulcanMk1'),
        launchTanksTwin=count('Cannon6TwinAslt'),ourUnits=obs(0)[0],enemyUnits=obs(0)[1],
        units120=obs(120)[0],enemy120=obs(120)[1],units180=obs(180)[0],enemy180=obs(180)[1],
        damage3=milestones('R-Wpn-Cannon-Damage03'),damage6=milestones('R-Wpn-Cannon-Damage06'),
        loader=milestones('R-Wpn-Cannon-ROF02'),damage7=milestones('R-Wpn-Cannon-Damage07'),
        research7=milestones('R-Struc-Research-Upgrade07'),needle=milestones('R-Wpn-RailGun01'),
        needleOrders=n['orders'],needleComplete=n['completed'],needleAttacks=n['attackOrders'],cyborgRail=a['railBorgs'],
        healed=a['healed'],rebuilt=eng['rebuilt'],workersResumed=a['workersResumed'],kills=r['kills'],lost=r['lost'],
        structures=r['structures'],lostStructures=r['structures_lost'],decisionOverrides=sum(t[11] for t in f),
        lineReady=eng['release']/1000,centresReady=eng['fiveReady']/1000,replay=r['replay'])
    if new:
        assert len(load_frames(log,'T4'))==len(f)
        assert 0<=a['peakProgress']<=1
        save(folder/'decisions.json',dict(assessed=load_frames(log,'ASSESS'),regroup=load_frames(log,'REGROUP'),
            rally=load_frames(log,'RALLIED'),labs=load_frames(log,'LAB'),tactics=picked))
    return tempo
def aggregate(rows):
    total=lambda k:sum(r[k] for r in rows)
    return dict(count=len(rows),wins=sum(r['result']=='Win' for r in rows),losses=sum(r['result']=='Loss' for r in rows),
        draws=sum(r['result']=='Draw' for r in rows),kills=total('kills'),lost=total('lost'),buildings=total('structures'),
        exchange=round(total('kills')/total('lost'),3),needle=sum(bool(x['needle']) for x in rows),
        completed=total('needleComplete'),healed=total('healed'),regroups=total('regroup'),rallies=total('rallied'))
def history():
    check_gold()
    prev=[trace(i,False) for i in range(2,11)]
    assert [d['game'] for d in prev if d['result']=='Win']==[5,7,8]
    assert len(set(d['seed'] for d in prev))==9
    write_csv('Bastion-audit.csv',prev);save(T4/'Bastion-audit.json',prev)
    print(aggregate(prev))
def verify_t4():
    check_gold()
    assert read(T4/'lock.json')['package']==sha(T4PKG)
    with zipfile.ZipFile(T4PKG) as z:assert z.read(ENTRY)==script().encode()
    assert read(T4/'logic.json')['ready']
    rows=[]
    for r in read(T4/'results.json'):
        i=r['idx']
        assert read(T4/f'game{i:02d}/native.json')==r
        a=inspect_game(r,t4=True)
        assert not a['engineAlerts']
        rows.append(trace(i,True))
    assert len({a['seed'] for a in rows})==8==len({a['replay'] for a in rows})
    assert not {a['replay']for a in rows}&{a['replay'] for a in read(T4/'Bastion-audit.json')}
    assert [a['game'] for a in rows]==list(range(1,9))
    first=read(T4ROOT/'T4-games.json')
    assert not {r['seed'] for r in rows}&{r['seed'] for r in first+read(T4/'Bastion-audit.json')}
    assert all(r['replay'] not in {b['replay'] for b in first} for r in rows)
    write_csv('T4-games.csv',rows);save(T4/'T4-games.json',rows)
    print(aggregate(rows))
if __name__=='__main__':
    if sys.argv[1]=='old':history()
    elif sys.argv[1]=='new':verify_t4()
