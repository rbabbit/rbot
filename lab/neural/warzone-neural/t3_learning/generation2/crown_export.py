"""Read-only audit and delivery of the two tested packages. Never starts a game."""
from crown_report import *
from crown_checks import check_logic
def entry(i):
    return (CROWN if i==1 else SERIES)/f'game{i:02d}'
def export():
    check()
    check_logic()
    fixture=read(FIX/'tests/test.json')
    assert fixture['challenge']['techLevel']==1 and fixture['challenge']['bases']==3
    assert all(fixture['player_'+str(i)]['difficulty']=='Medium' for i in [0,1])
    base=[read(NEW/f'game{i:02d}/native.json') for i in range(1,11)]
    assert all(r['bot']==EXPECTED and r['opponent_js']==sha(SK/'bfc_trainer.js') and r['limitMinutes']==90 for r in base)
    rows=[];e=[];opponent=sha(SK/'bfc_trainer.js')
    for i in range(1,11):
        d=entry(i)
        r=read(d/'native.json')
        a=read(d/'row.json')
        job=Path(r['job'])
        assert r['idx']==i and r['opponent_js']==opponent and r['bot']==sha(job/'bot.wz')==sha(BOT if i==1 else PACKAGE)
        assert r['replay']==a['replay']==sha(job/'match.wzrp')
        assert all(a[k]==r[k] for k in ['kills','lost','structures','seconds'])
        assert a['result']=={-1:'Loss',1:'Win',0:'Draw'}[r['outcome']]
        assert r['replay'] not in {b['replay'] for b in base}
        s=(job/'engine.log').read_text(errors='replace')
        assert 'Version: 4.7.0' in s
        assert not any(msg in s.lower() for msg in ['assert in warzone','uncaught exception','error   |','referenceerror','typeerror','syntaxerror'])
        if i==1:
            (SERIES/'replays').mkdir(exist_ok=True)
            shutil.copyfile(job/'match.wzrp',SERIES/'replays/Game-01.wzrp')
        assert sha(SERIES/f'replays/Game-{i:02d}.wzrp')==r['replay']
        a['build']='Crown' if i==1 else 'Bastion'
        rows.append(a)
        e.append(read(d/'evidence.json'))
    assert len({r['seed'] for r in rows})==len({r['replay'] for r in rows})==10
    assert all(a['crew']==4 and a['firstArmyOrder']>=a['release'] and a['workersResumed']>=1 for a in rows)
    assert not any(a['engineAlerts'] for a in rows)
    assert all(x['roxRocketOrders']>0 for x in rows)
    n=read(entry(10)/'native.json');log=Path(n['job'])/'rbot3.0.log'
    needle=next(x for x in load_frames(log,'BUILT') if 'RailGun1Mk1' in x[3])
    aim=next(x for x in load_frames(log,'AIM') if x[1]==needle[1])
    attack=False
    for t,k,v in packets(1,[n]):
        if k!=112 or t!=aim[0] or v[:3]!=bytes([0,0,3]):continue
        oid,j=readNum(v,3)
        if oid==aim[2] and v[j:j+3]==bytes([0,0,1]) and readNum(v,j+3)[0]==needle[1]:attack=True
    assert attack
    save(SERIES/'needle.json',dict(built=needle,target=aim,replayVerified=attack))
    totals=lambda rows:{k:sum(x[k] for x in rows) for k in ('kills','lost','structures')}
    def summary(items):
        t=totals(items)
        return [sum(x.get('result')=='Win' or x.get('outcome')==1 for x in items),
                sum(x.get('result')=='Loss' or x.get('outcome')==-1 for x in items),
                t['kills'],t['lost'],round(t['kills']/t['lost'],3),t['structures']]
    totals_by_set={label:summary(items) for label,items in [('Trucks v2 baseline',base),('Crown, game 1',rows[:1]),('Bastion, games 2–10',rows[1:]),('All requested games',rows)]}
    def total(k):return sum(r[k] for r in rows)
    high,low=([sum(x['policy'][k].get(str(a),0) for x in e) for a in range(3)] for k in ['high','low'])
    count=lambda w,k:sum(v['milestones'][w][k] or 0 for v in e)
    with (SERIES/'games.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    notes=['# T3 Cannon vs BFC Trainer Rox','',
        'T3 won games 5, 7 and 8. The revised version, Bastion, won three of its nine games. Game 1 used Crown and is counted as a loss. No match was dropped or rerun. The comparison uses different seeds from the previous ten matches.','',
        '| Build | Wins | Losses | Kills | Units lost | Kills per loss | Enemy structures destroyed |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for label,vals in totals_by_set.items():notes.append('| '+label+' | '+' | '.join(map(str,vals))+' |')
    notes+=['','## Match evidence','',
        'Native Warzone 2100 4.7.0, RO_1v1Full_FIX, T1, full bases, Medium, 90 game minutes. T3 starts north, BFC south. The runner checked both script names, the fixture and package hashes, order packets, 500 ms decision logs, distinct seeds and final engine scores. The same original BFC Trainer script and modules played all ten.','',
        '| Game | T3 / BFC | Result | Time | Kills | Lost | Structures destroyed | Units healed | First main push |','|---|---|---|---:|---:|---:|---:|---:|---:|']
    for r,v in zip(rows,e):
        i=r['game']
        push=next((stamp(t) for t,m in v['tactics'] if m.startswith(('COUNTER ','ADVANCE ','RBOT PUSH ','POLICY_ADVANCE '))),'None')
        notes.append(f"| [{i}](replays/Game-{i:02d}.wzrp) | {r['t3']} / {r['bfc']} | {r['result']} | {clock(r['seconds'])} | {r['kills']} | {r['lost']} | {r['structures']} | {r['healed']} | {push} |")
    notes+=['','## What changed and what happened','',
        '- The old package omitted the rail and plasma branches and checked itself against a shortened equipment list. The new check compares designs with original BFC Cannon and the installed multiplayer data. It rejected five isolated omissions. Separate mocked factory checks reached all ten vehicle weapons and seven cyborg choices. These checks demonstrate code paths only.',
        '- Both builds keep the T3 decision network, constructors and replay logging. They adapt the column combat controller from the local RBot Cannon CounterRox source, including flanking, repair queues, targeting structures and coordinated pushes. The defence now spans 29 cells with two three-tile gates. The old line spanned 15.',
        '- In game 1 the main guard held indefinitely and the first combat order came at 2:07.5. Games 2–10 scheduled the most expensive builds first once 15 constructors were built or queued. Combat production started at 1:38.5 after the line was complete. The revised version also matched cyborg numbers to threats, permitted counterattacks before repeating guard orders and reopened safer work sites after bombardment.',
        f"- All ten games reached 15 trucks and built five repair centres with four assigned trucks. The audit counted {total('healed')} units gaining health beside completed centres, counting each ID once per game and excluding automatic and mobile repairs. The audit traced {total('followUps')} retreats through shelter, a later order and completed work. It counted {total('rebuilt')} post-opening rebuilds on the line.",
        f"- Factory logs show {total('cobra')} Cobra tanks on half-tracks and {total('twin')} Twin Assault Cannons. The earlier Viper/Leopard restriction is gone. All tanks in this run used Cobra. Heavier hulls and tracks remain unproven in matches.",
        '- Game 5 is the clearest win. Blue T3 sent a flanking group at 5:24 and committed its main force at 10:58. Pink BFC lost 36 structures. T3 won at 16:39.',
        '','## Limits and remaining defects','',
        f"- Needle research finished in four games, all after 20 minutes. There were {count('RailGun1Mk1','orders')} vehicle orders but only one completed Needle tank. In game 10 it left the factory at {stamp(needle[0])}. Unit {needle[1]} received a replay-confirmed attack order on {aim[2]} at {stamp(aim[0])}. This verifies the order only. Four Needle cyborgs finished across the series. No Rail Gun, Gauss or Plasma tanks finished. The wins came before Needle.",
        '- In all six Bastion losses the attack stalled before destroying a single structure. Compare games 5 and 10. The six unsuccessful main pushes began from 9:49 to 10:53. The three winning pushes began from 10:58 to 13:38. That association is worth checking against enemy strength and reinforcement timing. The sample cannot establish a fixed launch time.',
        f"- The old field model treated disappearing enemies as kills. That path is disabled in these builds. All scores use the Warzone engine. The field construction planner now uses live availability and safety checks. The archive preserves the previous model separately. {total('fieldCompleted')} additional field builds reached confirmed completion.",
        f"- The network was refitted on four historical teacher traces with all 56 strategic and 59 tactical inputs and balanced sampling. The ten new games were excluded from training. Strategic counts were {high} for anti-armour, siege and combined. Tactical counts were {low} for move, patrol and withdraw. The patrol class requests in-range fire when the safety checks pass. The tactical output changed {sum(v['policy']['overrides'] for v in e)} logged actions. None of those overrides occurred in the three wins. The controller still relies heavily on scripted decisions. This run does not isolate a learning benefit.",
        '- The same north start, one map and one opponent limit the comparison. A mocked blocked site, builder replacement and factory recovery check passed. Other starts, live factory recovery and unusual prerequisite availability remain unverified.',
        '','## Reproduction and files','',
        'Open the replays with the Warzone 2100 4.7 replay viewer. Replays.zip contains the map and all ten replays. Source-and-logs.zip includes both packages, code, training inputs, the opponent fixture and native logs. The installed game, Python environment and WSL runtime are external. games.csv uses seconds for match duration and milliseconds for opening events.','',
        f"- Bastion SHA-256 `{sha(PACKAGE)}`",
        f"- Crown SHA-256 `{sha(BOT)}`",
        f"- BFC main script SHA-256 `{opponent}`"]
    notes.insert(notes.index('## Reproduction and files')-1,'- The v2 high-level model chose combined in every observed decision and the tactical model always chose move. The new outputs vary. The class labels come from a rocket teacher. They are proxies for intent, and local combat rules still determine whether to act on them.')
    (SERIES/'Report.md').write_text('\n'.join(notes).replace('\\`','`')+'\n',encoding='utf8')
    print(totals_by_set,flush=True)
    pack()


def pack():
    with zipfile.ZipFile(SERIES/'Replays.zip','w',zipfile.ZIP_DEFLATED) as z:
        for i in range(1,11):
            z.write(SERIES/f'replays/Game-{i:02d}.wzrp',f'Game-{i:02d}.wzrp')
        z.write(FIX/'maps/2c-RO_1v1Full_FIX.wz','maps/2c-RO_1v1Full_FIX.wz')
    with zipfile.ZipFile(SERIES/'Source-and-logs.zip','w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        def local(path):z.write(path,path.relative_to(PROJECT.parent).as_posix())
        for p in HERE.iterdir():
            if p.suffix in ('.py','.js'):local(p)
        local(PROJECT/'external_runner.py')
        local(REF)
        local(PROJECT/'AGENTS.md')
        for p in FIX.rglob('*'):
            if p.is_file() and p.suffix in ('.js','.json','.gdb','.wz'):
                z.write(p,'fixture/'+p.relative_to(FIX).as_posix())
        for p in [BASE,ROOT/'brain/candidate/model.json',ROOT/'brain/candidate/bot.wz',ROOT/'opponent-checksums.json',
                  RUN/'evaluation/lock.json',RUN/'candidate/bot.wz',FIELD/'lock.json',PARENT,TRUCKS,NEW/'games.csv']:
            local(p)
        for root in [CROWN,SERIES,TRAIN]:
            for p in root.rglob('*'):
                if p.is_file() and p.suffix in ('.json','.md','.js','.wz','.csv'):local(p)
        for r in read(TRAIN/'memory.json'):
            if r['opponent']=='teacher':
                z.write(Path(r['job'])/'opponent.1.log',f"teacher/game{r['idx']:02d}/opponent.1.log")
        for i in range(1,11):
            job=Path(read(entry(i)/'native.json')['job'])
            for name in ['engine.log','rbot3.0.log','outcome.json']:
                z.write(job/name,f'logs/game{i:02d}/'+name)
    for p in [PACKAGE,BOT,SERIES/'Replays.zip',SERIES/'Source-and-logs.zip']:
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None
            assert len(z.namelist())==len(set(z.namelist()))
            if p.name=='Replays.zip':
                for i in range(1,11):assert hashlib.sha256(z.read(f'Game-{i:02d}.wzrp')).hexdigest()==read(entry(i)/'native.json')['replay']
        print(p.name,p.stat().st_size)
if __name__=='__main__':export()
