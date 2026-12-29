"""Evidence for one locked T4 Command batch. No evaluation data enters training."""
from t4_recovery_audit import follow,inspect_game,trace,aggregate,load_frames,T4,Counter,readNum,packets
from command_build import *
from command_fit import predict
import csv

def engine(row):
    return json.JSONDecoder().raw_decode((Path(row['job'])/'engine.log').read_text(errors='replace').rsplit('__REPORTextended__',1)[1])[0]
def power(row):
    info=engine(row)
    times=[{a['name']:a['time']/1000 for a in info['researchComplete'] if a['position']==i} for i in (0,1)]
    return [a.get('R-Struc-Power-Upgrade01') for a in times]
def policy(row):
    slot=OUT/f"game{row['idx']:02}"
    path=Path(row['job'])/'t4.0.log'
    plan=load_frames(path,'PLAN')
    assert len(plan)>8 and all(y[0]-x[0]==1500 for x,y in zip(plan,plan[1:]))
    predictions=predict(read(OUT/'model.json'),[a[1] for a in plan])
    assert np.allclose(predictions,[a[2] for a in plan],atol=1e-6)
    # Compare against actual future armed health. No labels within 30 s of termination.
    err=[]
    for a,b in zip(plan[10:],plan[30:]):
        if a[1][0]*150<12:continue
        assert b[0]==a[0]+30000
        delta=b[11]-a[11]
        err.append([a[0],a[12],delta,abs(delta-a[12]),abs(delta)])
    assert len(err)>0
    risk=load_frames(path,'RISK')
    ready=load_frames(path,'ASSESS')
    phases=load_frames(path,'PHASE')
    shocks=[a for a in risk if a[3]!=a[4]]
    holds=[a for a in ready if a[1]!=a[5]]
    decisions=[a for a in ready if a[1]]
    st=load_frames(path,'FINISHED')
    labs=load_frames(path,'LAB')
    game=engine(row);assert not game['game']['cheated']
    result={e['name']:e['time'] for e in game['researchComplete'] if e['position']==0}
    tech=sorted(stats()[0]);native=[]
    for t,k,v in packets(1,[row]):
        if k==114 and v[0]==0 and v[1]==1:
            _,i=readNum(v,2);idx,_=readNum(v,i)
            native.append([t,tech[idx]])
    byTech={k:t for t,k in native}
    for topic in ['R-Struc-Power-Upgrade01','R-Wpn-Cannon4AMk1','R-Wpn-Cannon5','R-Wpn-Cannon6TwinAslt','R-Wpn-RailGun01']:
        if topic in result:
            assert topic in byTech and byTech[topic]<result[topic]
            assert any(k==topic and t<result[topic] for t,_,k,*_ in labs)
    built=load_frames(path,'BUILT')
    def mix(t):
        return Counter(x[3][0] for x in built if x[3] and x[0]<=t)
    opening=mix(decisions[0][0] if decisions else game['gameTime'])
    # RISK is a sampled comparison at identical observed inputs. Never call it an alternate game.
    save(slot/'strategic.json',dict(phases=phases,forecast=err,plans=Counter(a[4] for a in plan),
      launch=decisions,forecastHolds=holds,forecastChoices=shocks,nativeResearch=native,finished=result,opening=opening))
    p,enemyPower=power(row)
    return dict(ourPowerSec=p,enemyPowerSec=enemyPower,powerBalance=game['playerData'][0]['power'],
        planChanges=sum(a[4]!=b[4] for a,b in zip(plan,plan[1:])),modes=len(set(a[4] for a in plan)),
        light=opening['Cannon1Mk1'],heavyBorg=sum(c for k,c in opening.items() if 'Hvywpn' in k),
        twin=opening['Cannon6TwinAslt'],forecastMAE=round(float(np.mean([a[3] for a in err])),3),
        baselineMAE=round(float(np.mean([a[4] for a in err])),3),changedRisk=len(shocks),changedReadiness=len(holds),
        retired=len(load_frames(path,'RECYCLE')),flight=len(load_frames(path,'WITHDRAW')))
def verify():
    preflight()
    prior=read(T4ROOT/'T4-games.json')+read(T4/'T4-games.json')+read(TEST.parent/'games.json')+read(TEST/'games.json')+read(T4/'Bastion-audit.json')
    if OUT!=INITIAL:
        prior+=read(INITIAL/'games.json')
        with zipfile.ZipFile(INITIAL/'T4.wz') as z,zipfile.ZipFile(BOT) as corrected:
            orig=z.read(ENTRY).splitlines()
            fresh=corrected.read(ENTRY).splitlines()
            changes=[(u,v) for u,v in zip(orig,fresh) if u!=v]
            assert len(orig)==len(fresh) and len(changes)==1
            assert all(line.startswith(b'const forecastNet=') for line in changes[0])
        assert sha(INITIAL/'T4.wz')==read(INITIAL/'lock.json')['package']
        preserved=T4ROOT.parent/'t4-preserved'
        for name,h in read(preserved/'checksums.json').items():
            assert sha(preserved/name)==sha(T4ROOT/name)==h
    rows=[]
    for r in read(OUT/'results.json'):
        assert r==read(OUT/f"game{r['idx']:02}/native.json")
        a=inspect_game(r,t4=OUT)
        assert not a['engineAlerts'],read(OUT/f"game{r['idx']:02}/evidence.json")['errors']
        item=trace(r['idx'],True,OUT)
        item.update(follow(r,OUT))
        item.update(policy(r))
        print('Command',r['idx'],item['result'],item['launch'],'power',item['ourPowerSec'],'light',item['light'],'research',r['topics'],'decisions',item['changedRisk'],item['changedReadiness'])
        rows.append(item)
    assert [r['game'] for r in rows]==list(range(1,N+1))
    for key in ['seed','replay']:
        if key=='seed' and OUT==INITIAL:
            # Preserve explicitly as diagnostic data, including the two colliding starts.
            assert rows[0]['seed']==rows[1]['seed']==897056853
            assert len({r[key] for r in rows})==N-1
        else:assert len({r[key] for r in rows})==N
        assert not {r[key] for r in rows}&{r[key] for r in prior}
    assert not {r['replay'] for r in rows}&{r['replay'] for r in read(OUT/'sources.json')}
    save(OUT/'games.json',rows)
    with (OUT/'games.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(aggregate(rows))
if __name__=='__main__':verify()