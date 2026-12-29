"""Cross-check T3 order telemetry against native replay packets, positions and final reports."""
from truck_run import *
import statistics
GATE,WALL,GUN,SHOP='A0HardcreteMk1Gate','A0HardcreteMk1Wall','WallTower02','A0RepairCentre3'
def replay_orders(r):
    production=[[],[]]; builds=set(); moves=set(); targets=set()
    with zipfile.ZipFile(MP) as z:structures=sorted(json.loads(z.read('stats/structure.json')))
    for t,k,v in packets(1,[r]):
        if v[0]>1:continue
        if k==113:
            fac,i=readNum(v,1)
            if v[i]==0:
                length,j=readNum(v,i+1)
                production[v[0]].append((t,v[j:j+length].decode(),fac))
        if k==112 and v[0]==0 and v[1]==0 and v[2] in (5,8):
            oid,i=readNum(v,3)
            if v[i:i+3]==bytes([1,0,1]):
                uid,i=readNum(v,i+3)
                if i==len(v):targets.add((t,uid,'repair' if v[2]==8 else 'finish',oid))
        if k!=112 or v[0]!=0 or v[1]!=1 or v[2] not in [2,4]:continue
        # Positive, signed world coordinates (128 world units per tile).
        x,i=readNum(v,3);y,i=readNum(v,i)
        if v[2]==4:
            ref,i=readNum(v,i);i+=2
            key=structures[ref-0x0d0000]
        # Single-droid packets suffice for unambiguous order attribution.
        if v[i:i+2]!=bytes([0,1]):continue
        uid,i=readNum(v,i+2)
        if i!=len(v):continue
        if v[2]==4:builds.add((t,uid,key,x//256,y//256))
        else:moves.add((t,uid,x//256,y//256))
    return production,builds,moves,targets

def inspect_game(r):
    output=NEW/f"game{r['idx']:02d}"
    a=checks(r,TRUCKS,NEW)
    logs=defaultdict(list)
    with (Path(r['job'])/'rbot3.0.log').open(encoding='utf8') as f:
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
    assert ft==nt==15 and ready and muster<=lineTime<release
    assert len(logs['MUSTER'])==len(logs['RELEASE'])==1
    fleet=logs['FLEET']
    assert max(len(d) for _,d in fleet)==15
    live=next({d[0] for d in group} for ms,group in fleet if ms>=muster)
    assert len(live)==15 and live=={d[0] for d in original}|{d[1] for d in logs['BUILT'] if d[0]<=muster}
    assert len([u for u in us if u[0]<release])==11 and all(k=='Truck' for t,k,d in us if t<release)
    army=min(t for t,k,d in us if k in TANK+BORG+['CyborgChaingun'])
    made=min(d[0] for d in logs['BUILT'] if d[3])
    assert release<=army<made
    assert Counter(p['key'] for p in line)=={WALL:10,GUN:2,GATE:3}
    assert len({p['y'] for p in line})==1 and max(p['x'] for p in line)-min(p['x'] for p in line)==14
    assert len(actual)==len({d[0] for d in actual})==len(line)
    assert all((p['x'],p['y'])==(d[1],d[2]) for p,d in zip(line,actual))
    tasks=logs['TASK'];ends=logs['TASKEND']
    for p in line:
        assert any(muster<=t<release and (k,x,y)==(p['key'],p['x'],p['y']) for t,d,k,x,y in builds)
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
    data=dict(game=r['idx'],t3=a['t3'],bfc=a['bfc'],seed=a['seed'],result={1:'Win',-1:'Loss',0:'Draw'}[r['outcome']],
            seconds=r['seconds'],kills=r['kills'],lost=r['lost'],structures=r['structures'],muster=muster,
            release=release,firstArmyOrder=army,firstCombatBuilt=made,crew=len(crew),fiveReady=full,
            healed=a['confirmedHealed'],wallHits=counts['wall'],gateHits=counts['gate'],
            retreatOrders=len(falls),retreatsObserved=len(retreat),workersBack=len({e['move'][1] for e in retreat}),
            workersResumed=len({e['move'][1] for e in resumed}),followUps=len(resumed),repairJobs=jobs['repair'],
            rebuilt=sum(1 for e in ends if e[2]=='build' and e[6] and (e[4],e[5]) in front and e[0]>release),
            truckOrders=sum(1 for u in us if u[1]=='Truck'),roxRocketOrders=sum('Rocket' in k for t,k,d in rox))
    save(output/'engineering.json',dict(summary=data,example=event,opening=line,facilities=placements,initialCrew=sorted(crew),
        enemyProduction=dict(Counter(k for _,k,d in rox)),jobsCompleted=dict(jobs),observedReturns=resumed))
    replay=NEW/f"replays/Game-{r['idx']:02d}.wzrp"
    replay.parent.mkdir(exist_ok=True)
    if not replay.exists():shutil.copyfile(Path(r['job'])/'match.wzrp',replay)
    assert sha(replay)==r['replay']
    print('Engineering',r['idx'],'release',release,'five ready',full,'observed',len(retreat),'resumed',len(resumed),flush=True)
    return data

def clock(seconds):
    mm,ss=divmod(int(seconds),60)
    return f"{mm}:{ss:02d}"
def stamp(ms):
    return clock(ms/1000)+f".{ms%1000//100}"
def publish(rows):
    assert len(rows)==10 and len({r['seed'] for r in rows})==10
    assert [r['game'] for r in rows]==list(range(1,11))
    assert len({sha(p) for p in (NEW/'replays').glob('Game-*.wzrp')})==10
    baseline()
    assert assemble()==TRUCKS and get_cfg(TRUCKS)==get_cfg(PARENT)
    assert all(read(NEW/f"game{i:02d}/native.json")['bot']==sha(TRUCKS) for i in range(1,11))
    with (NEW/'games.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    def total(k):return sum(r[k] for r in rows)
    def matches(k):return sum(r[k]>0 for r in rows)
    def span(k):
        lo=min(r[k] for r in rows)
        hi=max(r[k] for r in rows)
        return stamp(lo) if lo==hi else f"{stamp(lo)} to {stamp(hi)}"
    tally=Counter(r['result'] for r in rows)
    lines=[
        '# T3 Cannon Trucks vs BFC Trainer Rox',
        '',
        f"**{tally['Win']} wins, {tally['Loss']} losses, {tally['Draw']} draws** in ten scored matches. T3 killed {total('kills')} units, lost {total('lost')} and destroyed {total('structures')} enemy structures.",
        '',
        'Warzone 2100 4.7.0 ran headless on RO_1v1Full_FIX with full bases, T1, Medium, full-map information and a 90-minute game limit. T3 started in the north and the original BFC Trainer Rox in the south. The opponent files matched their recorded checksums. The ten replays have distinct seeds. T3 used the same frozen Cannon Field weights throughout. No results went into training.',
        '',
        '## Opening',
        '',
        f"- All ten games started with four constructors. Five factories queued 11 more. T3 first had 15 live trucks at {span('muster')}.",
        f"- Eleven builders completed ten hardcrete wall tiles, a three-tile gate and two cannon hardpoints. The line was complete at {span('release')}. The first combat order went out at {span('firstArmyOrder')}, and the first combat unit rolled out at {span('firstCombatBuilt')}.",
        f"- Four of the fifteen trucks were assigned to repair centres. Once research finished, four started at once and one built the fifth. Every match had all five ready by {stamp(max(r['fiveReady'] for r in rows))}. Each centre sits three tiles from its factory centre along the direction of travel, offset one or two tiles sideways to leave the exit open.",
        f"- In {matches('workersBack')}/10 games a retreat after a fortification hit was verified by both a replay move packet and at least three tiles of observed rearward movement. In {matches('workersResumed')}/10 the same truck later received a verified work order and its site reached completion. These are conservative counts, excluding grouped packets and unobserved movement.",
        '',
        f"Across the ten games, the engine recorded {total('repairJobs')} successful structure repairs after the opening and {total('rebuilt')} replacements on the original line. The replay checks confirmed {total('followUps')} returns to productive work after withdrawal. The counts refer to events, so a single worker can contribute several.",
        '',
        '## Match results',
        '',
        '| Game | T3 / Rox | Result | Time | Kills / losses | Healed | Withdrawals | Follow-ups | Repairs | Rebuilt tiles |',
        '|---:|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in rows:
        lines.append(f"| {r['game']} | {r['t3']} / {r['bfc']} | {r['result']} | {clock(r['seconds'])} | {r['kills']} / {r['lost']} | {r['healed']} | {r['retreatsObserved']} | {r['followUps']} | {r['repairJobs']} | {r['rebuilt']} |")
    lines.extend(['',
        'Withdrawals and follow-ups count events. A truck may retreat several times in a game. A follow-up is the first completed job for the same truck after shelter and clearance, before its next retreat. Repairs count restored structures after all five centres were first active. Rebuilt tiles count replacement builds on the original line. Healed counts distinct combat units gaining health beside the same centre on consecutive half-second samples, excluding mobile and automatic repair.',
        '',
        '## Replay examples',
        ''])
    for r in rows:
        ex=read(NEW/f"game{r['game']:02d}/engineering.json")['example']
        if not ex or 'finished' not in ex:continue
        _,d,x,y,*_=ex['move']
        done=ex['finished']
        lines.append(f"- Game {r['game']}, truck {d}. The {ex['hit'][4]} took fire at {stamp(ex['hit'][0])}. The truck withdrew from ({x}, {y}) to ({ex['shelter'][2]}, {ex['shelter'][3]}) by {stamp(ex['shelter'][0])}. It received a {ex['task'][2]} order at {stamp(ex['task'][0])} and finished at ({done[4]}, {done[5]}) at {stamp(done[0])}.")
    lines.extend(['','## Scope and files','',
        'The opening is fixed. Live orders, health, research, construction state, route safety and nearby enemy weapon ranges guide individual assignments. The learned policy can still invest in field positions after the opening. Engineers can still die under sustained fire. Only the north full-base matchup was tested.',
        '',
        'An earlier development pilot lost. It exposed premature returns between volleys. The scored build adds a nine-second cooldown on ground within enemy range and keeps idle trucks in shelter for useful assignments. The pilot is excluded from the ten rows.',
        '',
        'The replay archive includes the map. Use the Warzone 2100 4.7 replay viewer. In games.csv, seconds measures match length and the opening event times are in milliseconds. The source archive includes the playable bot, source, fixture, per-game audits and raw logs. The engine installation is external.',
        '',
        f"T3 SHA-256 `{sha(TRUCKS)}`", f"BFC main script SHA-256 `{sha(SK/'bfc_trainer.js')}`"])
    (NEW/'Report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    with zipfile.ZipFile(NEW/'Replays.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted((NEW/'replays').glob('Game-*.wzrp')):z.write(p,p.name)
        for f in ['Report.md','games.csv']:z.write(NEW/f,f)
        z.write(FIX/'maps/2c-RO_1v1Full_FIX.wz','maps/2c-RO_1v1Full_FIX.wz')
    with zipfile.ZipFile(NEW/'Source-and-logs.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in HERE.iterdir():
            if p.suffix in ['.py','.js']:z.write(p,'warzone-neural/t3_learning/generation2/'+p.name)
        z.write(PROJECT/'external_runner.py','warzone-neural/external_runner.py')
        for p in FIX.rglob('*'):
            if p.is_file() and p.suffix in ('.js','.json','.gdb','.wz'):
                z.write(p,'fixture/'+p.relative_to(FIX).as_posix())
        for p in [BASE,ROOT/'brain/candidate/model.json',ROOT/'brain/candidate/bot.wz',ROOT/'opponent-checksums.json',
                  RUN/'evaluation/lock.json',RUN/'candidate/bot.wz',FIELD/'lock.json',PARENT]:
            z.write(p,'t3-bot/'+p.relative_to(ROOT).as_posix())
        for folder in [TRAIN,NEW]:
            for p in folder.rglob('*'):
                if p.is_file() and p.suffix in ('.wz','.js','.json','.md','.csv'):
                    z.write(p,'t3-bot/'+p.relative_to(ROOT).as_posix())
        for i in range(1,11):
            job=Path(read(NEW/f'game{i:02d}/native.json')['job'])
            for k in ['engine.log','rbot3.0.log','outcome.json']:z.write(job/k,f'logs/game{i:02d}/'+k)
    for p in [TRUCKS,NEW/'Replays.zip',NEW/'Source-and-logs.zip']:
        with zipfile.ZipFile(p) as z:assert z.testzip() is None
    print('\n'.join(lines[:22]),flush=True)
if __name__=='__main__':
    publish([inspect_game(read(NEW/f'game{i:02d}/native.json')) for i in range(1,11)])