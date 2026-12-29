"""Replay and engine checks shared by T3 Cannon and T4."""
from crown_final import *
import csv
def reference_orders():
    code=(SK/'bfc_trainer/dumbProduction.js').read_text(encoding='utf8')
    tanks,borgs=[ast.literal_eval(a) for a in re.findall(r'CANNON:\s*(\[.*?\])',code)]
    borgs.extend(stats()[0]['R-Cyborg-Hvywpn-Acannon']['resultComponents'])
    return tanks,borgs

def series_config(row,t4):
    if isinstance(t4,Path):
        return t4/'T4.wz',t4,"t4.js","t4"
    if t4:
        from t4_run import T4,T4PKG
        return T4PKG,T4,"t4.js","t4"
    bot,out=(BOT,CROWN) if row['idx']==1 else (PACKAGE,SERIES)
    return bot,out,"rbot3.js","t3"
def validate(row,t4=False):
    bot,out,entry,slot=series_config(row,t4)
    TANK,BORG=reference_orders()
    # Audit the actual orders, not just the JS that proposed them.
    assert row['opponent']=='original' and row['bot']==sha(bot)
    row=dict(row,audit=audit(row,entry))
    report=verify_native(row,True,entry)
    j=Path(row['job'])
    log=j/(Path(entry).stem+'.0.log')
    built=load_frames(log,'BUILT')
    finished=load_frames(log,'FINISHED')
    sites=load_frames(log,'FACILITY')
    counts=Counter(b[3][0] if b[3] else 'utility' for b in built)
    assert len(built)==len({b[1] for b in built})==row['built']
    assert all(counts[k]<=report['productionOrders'].get(k,0) for k in TANK+BORG)
    assert set(counts)<=set(TANK+BORG+['utility','AAGun2Mk1','Bomb1-VTOL-LtHE','Bomb2-VTOL-HvHE','Bomb4-VTOL-HvyINC'])
    assert sum(counts[k] for k in TANK)>0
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
    if t4:result[slot]=result.pop('t3')
    save(out/f"game{row['idx']:02d}"/'audit.json',result)
    return result

def inspect_game(r,t4=False):
    TANK,BORG=reference_orders()
    _,folder,entry,slot=series_config(r,t4)
    output=folder/f"game{r['idx']:02d}"
    a=validate(r,t4)
    logs=defaultdict(list)
    with (Path(r['job'])/(Path(entry).stem+'.0.log')).open(encoding='utf8') as f:
        for line in f:
            k,_,s=line.partition('@')
            if k in ('STARTCREW','MUSTER','RELEASE','FLEET','BUILT','LINE','CREW','HIRE','TASK','TASKEND',
                     'GARAGE','FACILITY','FALLBACK','SHELTER','CLEAR','RTB','CANCEL','HIT','FORT','CHOICE'):
                logs[k].append(json.loads(s))
    production,builds,moves,targets=replay_orders(r)
    us,rox=production
    assert any('Rocket' in k for t,k,d in rox)
    assert not any('Rocket' in k for t,k,d in us)
    _,cap,shops,factories,original,legal=logs['STARTCREW'][0]
    assert len(original)==4 and cap==15 and shops==len(factories)==5 and all(legal[:3])
    muster,ft=logs['MUSTER'][0]
    release,nt,ready,actual=logs['RELEASE'][0]
    lineTime,line=logs['LINE'][0]
    assert ft==nt==15 and ready and max(muster,lineTime)<release
    assert all(k=='Truck' for t,k,d in us if t<muster)
    assert len(logs['HIRE'])>=11 and max(v[0] for v in logs['HIRE'][:11])<=lineTime
    assert len(logs['MUSTER'])==len(logs['RELEASE'])==1
    fleet=logs['FLEET']
    assert max(len(d) for _,d in fleet)==15
    live=next({d[0] for d in group} for ms,group in fleet if ms>=muster)
    assert len(live)==15 and live=={d[0] for d in original}|{d[1] for d in logs['BUILT'] if d[0]<=muster}
    assert len([u for u in us if u[0]<release])==11 and all(k=='Truck' for t,k,d in us if t<release)
    army=min(t for t,k,d in us if k in TANK+BORG+['CyborgChaingun'])
    made=min(d[0] for d in logs['BUILT'] if d[3])
    assert release<=army<made
    assert {p['x']:p['key'] for p in line}=={x:GATE if x in (6,7,8,28,29,30) else GUN if x%3==0 or x in (4,32) else WALL for x in range(4,33)}
    assert len({p['y'] for p in line})==1 and max(p['x'] for p in line)-min(p['x'] for p in line)==28
    assert len(actual)==len({d[0] for d in actual})==len(line)
    assert all((p['x'],p['y'])==(d[1],d[2]) for p,d in zip(line,actual))
    tasks=logs['TASK'];ends=logs['TASKEND']
    for p in line:
        assert any(lineTime<=t<release and (k,x,y)==(p['key'],p['x'],p['y']) for t,d,k,x,y in builds)
    crew=set(logs['CREW'][0][1])
    placements=[g[1] for g in logs['GARAGE']]
    fac={p['id']:p for p in factories}
    assert len(crew)==4 and len(placements)==len({p['factory'] for p in placements})==5
    assert all(abs(p['y']-fac[p['factory']]['y'])==3 and
               1<=abs(p['x']-fac[p['factory']]['x'])<=2 and p['x'] not in [q['x'] for q in factories] for p in placements)
    locations={(p['x'],p['y']) for p in placements}
    full=min(t for t,c,*rest in logs['FACILITY'] if {(x,y) for _,x,y in c}==locations)
    service=[(t,d,k,x,y) for t,d,op,k,x,y,*rest in tasks if op=='build' and k==SHOP and t<=full]
    assert set(service)<=builds and {e[1] for e in service}==crew and {e[3:] for e in service}==locations
    assert {e[1] for e in service[:4]}==crew and len({e[0] for e in service[:4]})==1
    # Require a retreat packet and a later engine-observed rearward move by the same id.
    # Credit follow-up work only after that ID is released and a task reaches completion.
    hits=logs['HIT']; falls=logs['FALLBACK']; retreat=[]; resumed=[]; repairs=[]
    front={(x,y) for _,x,y in actual}
    for t,d,x,y,tx,ty in falls:
        if (t,d,tx,ty) not in moves or ty>=y:continue
        trigger=next((v for v in reversed(hits) if 0<=t-v[0]<=9000 and v[4]!='truck'),None)
        if not trigger:continue
        sheltered=next((v for v in logs['SHELTER'] if v[1]==d and t<v[0]<=t+20000 and v[3]<=y-3),None)
        if not sheltered:continue
        if not any(ms==sheltered[0] and any(u[0]==d and u[1:3]==sheltered[2:4] for u in group)
                   for ms,group in fleet):continue
        item=dict(hit=trigger,move=[t,d,x,y,tx,ty],shelter=sheltered)
        retreat.append(item)
        clear=next((v for v in logs['CLEAR'] if v[1]==d and v[0]>=sheltered[0]),None)
        if not clear:continue
        next_retreat=min([v[0] for v in falls if v[1]==d and v[0]>t]+[10**10])
        for work in tasks:
            start,uid,op,key,wx,wy,*_=work
            if uid!=d or not clear[0]<=start<next_retreat:continue
            end=next((e for e in ends if e[1:6]==work[1:6] and start<e[0]<next_retreat),None)
            if end and end[6]:
                if op in ('finish','repair'):
                    if (start,uid,op,end[7]) not in targets:continue
                elif (start,uid,key,wx,wy) not in builds:continue
                result=dict(item,clear=clear,task=work,finished=end)
                resumed.append(result)
                if (wx,wy) in front or op in ['repair','finish']:repairs.append(result)
                break
    event=min(resumed,key=lambda e:(e['hit'][4]!='wall',e['task'][2]!='repair',e['hit'][0]),default=next(iter(retreat),None))
    counts=Counter(v[4] for v in hits)
    jobs=Counter(e[2] for e in ends if e[6] and e[0]>full)
    data=dict(game=r['idx'],t3=a[slot],bfc=a['bfc'],seed=a['seed'],result={1:'Win',-1:'Loss',0:'Draw'}[r['outcome']],
            seconds=r['seconds'],kills=r['kills'],lost=r['lost'],structures=r['structures'],muster=muster,
            release=release,firstArmyOrder=army,firstCombatBuilt=made,crew=len(crew),fiveReady=full,
            healed=a['confirmedHealed'],wallHits=counts['wall'],gateHits=counts['gate'],
            retreatOrders=len(falls),retreatsObserved=len(retreat),workersBack=len({e['move'][1] for e in retreat}),
            workersResumed=len({e['move'][1] for e in resumed}),followUps=len(resumed),repairJobs=jobs['repair'],
            rebuilt=sum(1 for e in ends if e[2]=='build' and e[6] and (e[4],e[5]) in front and e[0]>release),
            truckOrders=sum(1 for u in us if u[1]=='Truck'),roxRocketOrders=sum('Rocket' in k for t,k,d in rox))
    if t4:data[slot]=data.pop('t3')
    save(output/'engineering.json',dict(summary=data,example=event,opening=line,facilities=placements,initialCrew=sorted(crew),
        enemyProduction=dict(Counter(k for _,k,d in rox)),jobsCompleted=dict(jobs),observedReturns=resumed))
    replay=folder/f"replays/Game-{r['idx']:02d}.wzrp"
    replay.parent.mkdir(exist_ok=True)
    if not replay.exists():shutil.copyfile(Path(r['job'])/'match.wzrp',replay)
    assert sha(replay)==r['replay']
    print('Engineering',r['idx'],'release',release,'five ready',full,'observed',len(retreat),'resumed',len(resumed),flush=True)
    return detail(r,data,a,us,rox,folder,entry)


def detail(r,data,a,us,rox,folder,entry):
    j=Path(r['job'])
    out=folder/f"game{r['idx']:02d}"
    log=j/(Path(entry).stem+'.0.log')
    frames=frames_for(r,entry)
    orders=Counter(); targets=Counter(); accepted=Counter()
    for t,k,v in packets(1,[r]):
        if k!=112 or v[0]!=0 or v[1]==2:continue
        orders[v[2]]+=1
        if v[1]==0 and v[2]==3:
            oid,i=readNum(v,3)
            targets[t,oid]+=1
    hits=load_frames(log,'AIM')
    units=Counter();structure=Counter()
    for t,d,oid,kind,wpn in hits:
        if targets[t,oid]:
            targets[t,oid]-=1
            (structure if kind else units)[wpn]+=1
    for t,d,op,key,x,y,done,*_ in load_frames(log,'TASKEND'):
        if done and op=='field':accepted[key]+=1
    complete={k:t for t,k in load_frames(log,'FINISHED')}
    built=load_frames(log,'BUILT')
    totals=Counter(t[4] for t in built if t[3])
    drive=Counter(t[5] for t in built if t[3])
    auditlog=audit(r,entry)
    milestones={}
    for k,weapon in [('R-Wpn-Cannon4AMk1','Cannon4AUTOMk1'),('R-Wpn-RailGun01','RailGun1Mk1'),
                     ('R-Wpn-RailGun02','RailGun2Mk1'),('R-Wpn-RailGun03','RailGun3Mk1'),
                     ('R-Wpn-PlasmaCannon','Laser4-PlasmaCannon'),('R-Wpn-Cannon6TwinAslt','Cannon6TwinAslt'),
                     ('R-Wpn-RailGun01','Cyb-Wpn-Rail1'),('R-Cyborg-Hvywpn-RailGunner','Cyb-Hvywpn-RailGunner')]:
        start=[t for t,name,f in us if name==weapon]
        end=[v[0] for v in built if v[3] and v[3][0]==weapon]
        if start:assert complete[k]<=min(start)
        if end:assert start and min(start)<min(end) and len(end)<=len(start)
        milestones[weapon]=dict(researched=complete.get(k),ordered=min(start,default=None),firstBuilt=min(end,default=None),
                                orders=len(start),completed=len(end),attackOrders=units[weapon]+structure[weapon])
    tactical=[v for v in load_frames(log,'TACTIC') if not v[1].startswith(('BUDGET','MOUT','XP','FIXED','REFIRE'))]
    hints=Counter(v[1] for v in load_frames(log,'DESIGN'))
    stage=(j/'engine.log').read_text(errors='replace')
    errors=[l[:200] for l in stage.splitlines() if any(x in l.lower() for x in ['uncaught','syntaxerror','referenceerror','typeerror','assertion failed','error   |','exception:'])]
    priors=read(CROWN/'fit.json')
    assert r['replay'] not in priors['sources']
    value=dict(replayAttackPackets=dict(orders),structureAttacks=structure,unitAttacks=units,fieldCompleted=accepted,
        research=complete,bodies=totals,propulsion=drive,milestones=milestones,policy=auditlog,designByHighAction=hints,
        tactics=tactical,errors=errors[:20],score={k:r[k] for k in ('kills','lost','structures','structures_lost','outcome')})
    save(out/'evidence.json',value)
    data.update(needle=milestones['RailGun1Mk1']['completed'],rail=milestones['RailGun2Mk1']['completed'],gauss=milestones['RailGun3Mk1']['completed'],
        railBorgs=milestones['Cyb-Wpn-Rail1']['completed']+milestones['Cyb-Hvywpn-RailGunner']['completed'],
        twin=milestones['Cannon6TwinAslt']['completed'],plasma=milestones['Laser4-PlasmaCannon']['completed'],cobra=totals['Body5REC'],
        structureAttacks=sum(structure.values()),unitAttacks=sum(units.values()),ordersToRepair=orders[14],fieldCompleted=sum(accepted.values()),
        peakProgress=round(auditlog['max_progress'],4),engineAlerts=len(errors),structuresLost=r['structures_lost'],replay=r['replay'])
    save(out/'row.json',data)
    return data
def evidence(i):
    slot=(CROWN if i==1 else SERIES)/f'game{i:02d}'
    return inspect_game(read(slot/'native.json'))
