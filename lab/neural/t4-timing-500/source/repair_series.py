"""Ten fresh 90-minute evaluation games, using the same frozen cannon build."""
from cannon import *
import concurrent.futures as cf
import threading
BOT=OUT/'T3-Cannon-Repair.wz'
COLOURS=['Green','Orange','Grey','Black','Red','Blue','Pink','Cyan','Yellow','Purple','White','Bright blue','Neon green','Infrared','Ultraviolet','Brown']

def checks(row,bot=BOT,out=OUT):
    # Audit the actual orders, not just the JS that proposed them.
    assert row['opponent']=='original' and row['bot']==sha(bot)
    row=dict(row,audit=audit(row))
    report=verify_native(row,True)
    j=Path(row['job'])
    log=j/'rbot3.0.log'
    built=load_frames(log,'BUILT')
    finished=load_frames(log,'FINISHED')
    sites=load_frames(log,'FACILITY')
    counts=Counter(b[3][0] if b[3] else 'utility' for b in built)
    assert len(built)==len({b[1] for b in built})==row['built']
    assert all(counts[k]<=report['productionOrders'].get(k,0) for k in TANK+BORG)
    assert set(counts)<=set(TANK+BORG+['utility','CyborgChaingun'])
    assert counts['Cannon1Mk1']>0
    research=[ms for ms,k in finished if k=='R-Struc-RepairFacility']
    assert research and sites and research[0]<=sites[0][0]
    with zipfile.ZipFile(MP) as z:
        tech=sorted(json.loads(z.read('stats/research.json'))).index('R-Struc-RepairFacility')
        facility=0x0d0000+sorted(json.loads(z.read('stats/structure.json'))).index('A0RepairCentre3')
    orders=[[],[]]; starts=[[],[]]; rtr=[0,0]
    for t,k,v in packets(1,[row]):
        if v[0]>1:continue
        if k==114 and v[1]==1:
            _,idx=readNum(v,2)
            if readNum(v,idx)[0]==tech:starts[v[0]].append(t)
        if k!=112 or v[1]==2:continue
        if v[2]==14:rtr[v[0]]+=1
        if v[2]==4:
            _,idx=readNum(v,3)
            _,idx=readNum(v,idx)
            if readNum(v,idx)[0]==facility:orders[v[0]].append(t)
    assert starts[0] and orders[0] and starts[0][0]<research[0]<=orders[0][0]<=sites[0][0]
    # Health increases across consecutive native snapshots next to a finished
    # facility. Exclude mobile repairs and self-repair to isolate treatment.
    auto=min([ms for ms,k in finished if k=='R-Sys-Autorepair-General']+[10**10])
    visited=set();healed={};returnedHealed=set();last={};observed=set()
    for t,centres,mobile,near in sites:
        observed.update(c[0] for c in centres)
        current={}
        for uid,x,y,hp,order,action in near:
            dist,cid=min(((x-cx)**2+(y-cy)**2,cid) for cid,cx,cy in centres)
            # structure.cpp selects units within 2.5 tiles independently of
            # their orders. Restrict to two tiles on both samples.
            if dist>4 or mobile or t>=auto:continue
            if order==14:visited.add(uid)
            current[uid]=(t,cid,hp,order,action)
            if uid in last:
                old,c0,h0,o0,a0=last[uid]
                if old+500==t and c0==cid and hp-h0>=1:
                    healed.setdefault(uid,[old,cid,h0,hp])
                    if o0==14 or order==14:returnedHealed.add(uid)
        last=current
    result=dict(report,structuresCompleted=len(observed),maxCentres=max(len(f[1]) for f in sites),
        firstRepairResearchMs=research[0],firstCentreMs=sites[0][0],repairOrders=rtr,centreBuildOrders=orders,
        researchOrders=starts,returnedNearby=len(visited),returnedHealed=len(returnedHealed),confirmedHealed=len(healed),
        healingExamples=healed,completedByWeapon=dict(counts),tanks=sum(counts[k] for k in TANK),
        cyborgs=sum(counts[k] for k in BORG),t3=COLOURS[report['playerColour']],bfc=COLOURS[report['opponentColour']],
        replay=row['replay'],candidate=row['bot'])
    print('Verified',row['idx'],result['result'],result['seconds'],'seed',result['seed'],'centres',len(observed),
          'peak',result['maxCentres'],'healed',len(healed),'first',sites[0][0],flush=True)
    save(out/f"game{row['idx']:02d}"/'audit.json',result)
    return result

def play():
    assert build()==BOT
    first=checks(game(OUT,1,BOT,'original'))
    assert first['confirmedHealed']>0
    # WZ seeds match starts from the clock. Space launches to avoid sharing
    # a start second, then verify the seeds in the completed replay headers.
    lock=threading.Lock()
    next_start=0.0
    def run_one(n):
        nonlocal next_start
        if not (OUT/f'game{n:02d}'/'native.json').exists():
            with lock:
                time.sleep(max(0,next_start-time.monotonic()))
                next_start=time.monotonic()+2.5
        return checks(game(OUT,n,BOT,'original'))
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        results=[first]+list(pool.map(run_one,range(2,11)))
    assert len({v['replay'] for v in results})==10
    assert sha(BOT)==first['candidate']
    baseline()
    print('Complete',Counter(r['result'] for r in results),'seeds',len({v['seed'] for v in results}))

if __name__=='__main__':
    if sys.argv[1:]==['check']:checks(read(OUT/'game01/native.json'))
    else:play()
