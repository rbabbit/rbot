"""Reconcile T4 Recovery with game-end reports, positions and native replay orders."""
from t4_recovery import *
from truck_report import replay_orders

def follow(r,OUT=OUT):
    job=Path(r['job'])
    log=job/'t4.0.log'
    withdraw=load_frames(log,'WITHDRAW')
    returned=load_frames(log,'RETURNED')
    guard=load_frames(log,'RESERVE')
    attacks=[(t,msg) for t,msg in load_frames(log,'TACTIC') if msg.startswith('COUNTER ')]
    rallies=load_frames(log,'RALLIED')
    shots=load_frames(log,'AIM')
    moves=replay_orders(r)[2]
    legs=[]
    for start,wave,initial,peak,local in withdraw:
        before={d[0]:d for d in initial}
        assert len(before)==len(initial) and all(pos[2]>40 for pos in initial)
        end=next((t for t,_ in attacks if t>start),None)
        arrived={}
        for t,idx,seen in returned:
            if idx!=wave:continue
            # Positions are sampled before the launch decision on the same tick.
            assert start<t and (not end or t<=end)
            for d in seen:
                assert d[0] in before and d[0] not in arrived and d[2]<=40
                arrived[d[0]]=[t,*d]
        lanes=sorted(m for m in moves if m[1] in before and start<=m[0]<(end or 5400000)
                     and m[2] in (6,7,8,28,29,30) and m[3]==37)
        ordered={m[1] for m in lanes}
        gateReturns={m[1] for m in lanes if m[1] in arrived and m[0]<arrived[m[1]][0]}
        atHome=[q[2] for q in guard if q[1]==wave]
        next_end=next((a[0] for a in withdraw if end and a[0]>end),5400000)
        outside={m[1] for m in moves if end and end<=m[0]<next_end and m[3]>40}
        refire={i for t,i,*rest in shots if end and end<=t<next_end and i in arrived}
        after=[a for a in rallies if a[1]==wave]
        legs.append(dict(wave=wave,at=start,peak=peak,contacts=local,initial=initial,returned=list(arrived.values()),
                        gateMoves=sorted(ordered),returnedAfterMove=sorted(gateReturns),firstOrders=lanes[:4],
                        maxFreshHome=max(atHome,default=0),rally=after,nextAttack=end,
                        outboundIDs=sorted(outside),returnedWithAttackOrder=sorted(refire)))
    assert len(legs)==len(load_frames(log,'REGROUP'))
    save(OUT/f"game{r['idx']:02d}/recovery.json",dict(recoveries=legs,attacks=attacks,
        rally=rallies,force=load_frames(log,'PUSH'),reserves=guard))
    return dict(sentHome=sum(len(x['initial']) for x in legs),crossed=sum(len(x['returned']) for x in legs),
        matchedMoves=sum(len(x['returnedAfterMove']) for x in legs),
        maxHome=max((x['maxFreshHome'] for x in legs),default=0),
        secondAttacks=sum(bool(x['nextAttack']) for x in legs),
        outbound=sum(len(x['outboundIDs']) for x in legs),
        refire=sum(len(x['returnedWithAttackOrder']) for x in legs),
        withdrawHP='/'.join(str(round(q[2],1)) for q in load_frames(log,'REGROUP')))
def verify(OUT=OUT,make=recovery_script,RUNS=RUNS):
    BOT4=OUT/"T4.wz"
    baseline()
    manifest=read(OUT/'lock.json')
    assert sha(BOT4)==manifest['package'] and sha(OUT/'t4.js')==manifest['source']
    with zipfile.ZipFile(BOT4) as z:
        assert z.read(ENTRY)==make().encode()==(OUT/'t4.js').read_bytes()
    rows=[]
    for r in read(OUT/'results.json'):
        assert read(OUT/f"game{r['idx']:02d}/native.json")==r
        a=inspect_game(r,t4=OUT)
        assert not a['engineAlerts'],read(OUT/f"game{r['idx']:02d}/evidence.json")['errors']
        row=trace(r['idx'],True,OUT)
        row.update(follow(r,OUT))
        print('Native',row['game'],row['result'],row['launch'],row['withdrawHP'],row['crossed'],row['sentHome'],row['secondAttacks'])
        rows.append(row)
    assert [r['game'] for r in rows]==list(range(1,RUNS+1))
    allrows=rows+read(T4/'T4-games.json')+read(T4ROOT/'T4-games.json')+read(T4/'Bastion-audit.json')
    for k in ('seed','replay'):assert len(set(r[k] for r in allrows))==len(allrows)
    save(OUT/'games.json',rows)
    with (OUT/'games.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(aggregate(rows))
if __name__=='__main__':verify()