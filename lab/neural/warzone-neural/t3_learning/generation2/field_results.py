"""Package the exact T3 cannon trial with a repeatable audit of the activated choices."""
from field_run import *
LABELS={1:'Win',0:'Draw',-1:'Loss'}
def elapsed(sec):
    return f'{int(sec)//60}m {int(sec)%60:02d}s'
def record(rows):
    c=Counter(r['result'] for r in rows)
    return f"{c['Win']} W / {c['Loss']} L / {c['Draw']} D"
def data(n):
    slot=FIELD/f'game{n:02d}'
    a,c,r=[read(slot/(k+'.json')) for k in ('audit','choices','native')]
    assert a['game']==c['game']==r['idx']==n
    assert a['replay']==c['replay']==r['replay'] and a['candidate']==r['bot']
    assert r['opponent_js']==sha(SK/'bfc_trainer.js') and r['opponent']=='original'
    assert r['limitMinutes']==90 and c['training']==(n<=8)
    job=Path(r['job'])
    assert sha(job/'match.wzrp')==a['replay'] and sha(job/'bot.wz')==r['bot']
    frames=frames_for(r)
    built=load_frames(job/'rbot3.0.log','BUILT')
    twins=[b[0] for b in built if 'Cannon6TwinAslt' in b[3]]
    supers=[b[0] for b in built if b[4]=='CyborgHeavyBody' and b[3]]
    # Descriptive comparison after the game, never used by the agent.
    threshold=max(min(twins),min(supers)) if twins and supers else float('inf')
    act=c['actions'];i=0;before=after=0
    for f in frames:
        while i+1<len(act) and act[i+1]['ms']<=f[0]:i+=1
        assert f[5]==int(act[i]['stance']=='advance')
        if f[0]<threshold:before+=1
        else:after+=1
    hold=lambda seq:round(100*sum(s[5]==0 for s in seq)/len(seq),1) if seq else None
    assert before+after==len(frames)
    walls=c['fortifications'].get('wall',0);guns=c['fortifications'].get('gun',0)
    assert walls+guns==len(c['completed'])
    return dict(game=n,phase='training' if n<=8 else 'evaluation',t3=a['t3'],bfc=a['bfc'],seed=a['seed'],
                result=LABELS[c['outcome']],seconds=r['seconds'],kills=r['kills'],losses=r['lost'],targets=r['structures'],
                centres=a['maxCentres'],healed=a['confirmedHealed'],walls=walls,guns=guns,
                holds=c['choices'].get('hold',0),advances=c['choices'].get('advance',0),
                switches=sum(u['stance']!=v['stance'] for u,v in zip(act,act[1:])),
                holdPct=hold(frames),priorHoldPct=hold(frames[:before]),laterHoldPct=hold(frames[before:]),
                bothBuiltAtSecond=None if not after else int(threshold/1000),
                firstAdvanceSecond=next((a['ms']//1000 for a in act if a['stance']=='advance'),None),
                requestedWalls=c['investment'].get('wall',0),requestedGuns=c['investment'].get('gun',0),
                saved=c['investment'].get('save',0),develop=c['investment'].get('develop',0),
                twinTanks=len(twins),superCyborgs=len(supers),tanks=a['tanks'],cyborgs=a['cyborgs'],
                candidate=r['bot'],replay=r['replay'])

def verify():
    baseline()
    rows=[data(n) for n in range(1,11)]
    lock=read(FIELD/'lock.json')
    assert lock['training']=={p.name:sha(p) for p in DATA.iterdir()}
    assert {r['candidate'] for r in rows[8:]}=={lock['candidate']}
    assert len({r['replay'] for r in rows})==10
    assert not set(r['replay'] for r in rows)&set(read(OUT/f"game{i:02d}/native.json")['replay'] for i in range(1,11))
    train=[]
    for tag,start,end in [('opening',1,1),('second',2,4),('third',5,8),('evaluation',9,10)]:
        bot=FIELD/tag/'bot.wz'
        model=fit(train)
        cfg=config(model,end<=8)
        assert get_cfg(bot)==cfg
        with zipfile.ZipFile(bot) as z:assert z.read('multiplay/skirmish/rbot3.js').decode()==compile_field(cfg)
        assert all(sha(bot)==r['candidate'] for r in rows[start-1:end])
        if tag!='evaluation':
            train+=[read(FIELD/f'game{i:02d}/choices.json') for i in range(start,end+1)]
            update=read(DATA/(tag+'.json'))
            assert update['games']==list(range(1,end+1)) and update['model']==fit(train)
            assert update['replays']==[r['replay'] for r in rows[:end]]
    assert {r['replay'] for r in rows[8:]}.isdisjoint(v['replay'] for v in train)
    return rows

def report(rows):
    txt=['# T3 Cannon vs BFC Trainer Rox','',
         f"**All ten games** — {record(rows)}. **Held-out games** — {record(rows[8:])}.",
         '',f"Warzone 2100 4.7.0 ran {len(set(r['seed'] for r in rows))} distinct starting seeds on RO_1v1Full_FIX. T3 started at the north end in slot 0. The original BFC Trainer Rox started at the south end in slot 1. All games used Medium difficulty, full bases, tech level 1, repairs and a 90-minute limit. Both bots had full-map information.",
         '', '| Game | T3 vs Rox | Result | Duration | Kills / losses | Enemy buildings destroyed | Walls | Cannon defences | Healed | Hold time |',
         '|---:|---|---|---|---:|---:|---:|---:|---:|---:|']
    for r in rows:
        txt.append(f"| {r['game']} | {r['t3']} vs {r['bfc']} | {r['result']} | {elapsed(r['seconds'])} | {r['kills']} / {r['losses']} | {r['targets']} | {r['walls']} | {r['guns']} | {r['healed']} | {r['holdPct']}% |")
    txt+=['','## Did the bot wait for stronger units?','',
        'The table compares decisions before and after T3 first produced both a Twin Assault Cannon tank and a heavy cyborg in that match. This is an analysis of build events. No condition required T3 to wait for either unit.',
        '', '| Game | First advance | Both types produced | Time holding before | Time holding after | Stance changes |',
        '|---:|---:|---:|---:|---:|---:|']
    when=lambda v:'—' if v is None else elapsed(v)
    pct=lambda v:'—' if v is None else str(v)+'%'
    for r in rows:
        txt.append(f"| {r['game']} | {when(r['firstAdvanceSecond'])} | {when(r['bothBuiltAtSecond'])} | {pct(r['priorHoldPct'])} | {pct(r['laterHoldPct'])} | {r['switches']} |")
    txt+=['', 'A stance is a group instruction sampled every half second. The first advance may precede the first combat unit. Units can still withdraw for repair. Buildings count only after completion. The healing count includes a unit once per match if its health rose at least one percentage point beside a finished centre over 500 ms without mobile or automatic repair.',
        '', '## How decisions were made','',
        'T3 retained the cannon build, repair research and existing neural weights. Two new contextual bandits chose a stance and an investment every 20 seconds. They could hold or advance and could save power, add a wall, place a cannon defence or request defence research. Observations included force strength, damage, enemy composition, current weapons, power, positioning and existing defences.',
        '', 'Games 1–8 allowed exploration and updated the decisions from real exchanges, force changes, damage to buildings and movement. After each training batch the model was refitted from those observations and the final result. Games 9–10 used one frozen model without exploration, updates or training feedback. Their replay hashes are absent from training.',
        '', 'The two decisions are learned. The available actions, 20-second cadence, rewards, tower selection, legal site checks, targeting, repair and unit movement still use designed rules. The test does not measure generalisation to other maps. Two held-out games are too few to establish an improvement.',
        '', '## Verification','',
        'The checks compared replay build orders with native structure IDs and completion states, reproduced the logged action scores and verified stance activation against the 500 ms control loop. The CSV records per-game seed, model hash, replay hash, completed units and decisions.',
        '', 'Evaluated bot SHA-256 is '+rows[-1]['candidate']+'.']
    (FIELD/'Report.md').write_text('\n'.join(txt)+'\n',encoding='utf8')

def export():
    rows=verify()
    report(rows)
    with (FIELD/'games.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    deploy=FIELD/'T3-Cannon-Field.wz'
    shutil.copyfile(FIELD/'evaluation/bot.wz',deploy)
    assert sha(deploy)==rows[-1]['candidate']
    (FIELD/'replays').mkdir(exist_ok=True)
    with zipfile.ZipFile(FIELD/'Replays.zip','w',zipfile.ZIP_DEFLATED) as z:
        for r in rows:
            p=FIELD/'replays'/f"Game-{r['game']:02d}.wzrp"
            if not p.exists():shutil.copyfile(Path(read(FIELD/f"game{r['game']:02d}/native.json")['job'])/'match.wzrp',p)
            assert sha(p)==r['replay']
            z.write(p,p.name)
        for f in ['Report.md','games.csv']:z.write(FIELD/f,f)
        z.write(FIX/'maps/2c-RO_1v1Full_FIX.wz','maps/2c-RO_1v1Full_FIX.wz')
    with zipfile.ZipFile(FIELD/'Source-and-logs.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in HERE.iterdir():
            if p.suffix in ['.py','.js']:z.write(p,'warzone-neural/t3_learning/generation2/'+p.name)
        z.write(PROJECT/'external_runner.py','warzone-neural/external_runner.py')
        for p in FIX.rglob('*'):
            if p.is_file() and p.suffix in ('.js','.json','.gdb','.wz'):
                z.write(p,'fixture/'+p.relative_to(FIX).as_posix())
        for p in [BASE,ROOT/'brain/candidate/model.json',ROOT/'brain/candidate/bot.wz',ROOT/'opponent-checksums.json',
                  RUN/'evaluation/lock.json',RUN/'candidate/bot.wz',TRAIN/'g3.json',TRAIN/'initial.json',BOT]:
            z.write(p,'t3-bot/'+p.relative_to(ROOT).as_posix())
        for p in FIELD.rglob('*'):
            if p.is_file() and p.suffix in ('.wz','.js','.json','.md','.csv'):z.write(p,'t3-bot/'+p.relative_to(ROOT).as_posix())
        for i in range(1,11):
            job=Path(read(FIELD/f'game{i:02d}/native.json')['job'])
            for k in ['engine.log','rbot3.0.log','outcome.json']:z.write(job/k,f'logs/game{i:02d}/'+k)
    for path in [FIELD/'Replays.zip',FIELD/'Source-and-logs.zip']:
        with zipfile.ZipFile(path) as z:assert not z.testzip()
    print((FIELD/'Report.md').read_text(encoding='utf8').encode('ascii','replace').decode()[:1960])
    print('Verified and packaged',sum(r['walls'] for r in rows),'walls',sum(r['guns'] for r in rows),'guns')
if __name__=='__main__':export()