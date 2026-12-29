"""Package exactly the ten games and the bot they ran. No training or engine calls."""
from repair_series import *

def elapsed(s):
    m,s=divmod(round(s),60)
    return f'{m}m {s:02d}s'

def label(r):
    return {'winner':'Win','loser':'Loss','draw':'Draw','contender':'Draw'}[r['result']]

def write_report(rows):
    c=Counter(label(r) for r in rows)
    seeds=len({r['seed'] for r in rows})
    total=lambda k:sum(r[k] for r in rows)
    span=lambda k:(min(r[k] for r in rows),max(r[k] for r in rows))
    high=sum((Counter(r['policyChange']['high']['topCounts']) for r in rows),Counter())
    low=sum((Counter(r['policyChange']['low']['topCounts']) for r in rows),Counter())
    repeats=[[r['game'] for r in rows if r['seed']==seed] for seed in {r['seed'] for r in rows}]
    repeated=' '.join('Games '+', '.join(map(str,ids))+' shared a seed.' for ids in repeats if len(ids)>1)
    report=['# T3 Cannon with repairs vs BFC Trainer Rox','',
        f"**{c['Win']} wins, {c['Loss']} losses, {c['Draw']} draws.** The ten games used {seeds} distinct starting seeds. T3 was Player in the north. The original BFC Trainer Rox started in the south.",
        '',
        'Warzone 2100 4.7.0 ran RO_1v1Full_FIX on Medium with full bases, tech level 1 and a 90-minute game clock limit. Both bots used their normal full-map information. T3 made decisions every 500 ms. The model stayed frozen and all ten results were excluded from training.',
        '',
        '| Game | T3 vs BFC | Result | Duration | Units killed / lost | Enemy structures destroyed | Peak centres | Units healed | With return order |',
        '|---:|---|---|---|---:|---:|---:|---:|---:|']
    for r in rows:
        report.append(f"| {r['game']} | {r['t3']} vs {r['bfc']} | {label(r)} | {elapsed(r['seconds'])} | {r['kills']} / {r['lost']} | {r['structures']} | {r['maxCentres']} | {r['confirmedHealed']} | {r['returnedHealed']} |")
    report+=['',repeated+' Each replay has a distinct checksum.',
        '',f"T3 destroyed {total('kills'):,} units and lost {total('lost'):,}. It destroyed {total('structures')} enemy structures. T3 built {total('tanks'):,} cannon tanks and {total('cyborgs'):,} cannon cyborgs.",
        '',f"The neural strategy chose combined arms {high['combined']:,} times in {sum(high.values()):,} decisions. The tactical network preferred moving on {low['move']:,} of {sum(low.values()):,} decisions. These are the network preferences before the scripted combat and repair rules took effect.",
        '','## Repair evidence','',
        f"T3 completed {total('structuresCompleted')} repair centres. The first centre finished at {elapsed(span('firstCentreMs')[0]/1000)} in every game." if span('firstCentreMs')[0]==span('firstCentreMs')[1] else f"T3 completed {total('structuresCompleted')} repair centres.",
        '',
        f"Across the ten games {total('confirmedHealed'):,} distinct combat units gained health beside a completed repair centre. Of those, {total('returnedHealed'):,} had an explicit return-for-repair order during an observed gain. Each unit counts once per game, even if it visited several centres.",
        '',
        'These are conservative counts. A unit had to gain at least one percentage point of health over consecutive half-second samples within two tiles of the same completed centre. The counts exclude periods with a mobile repair droid or with automatic repair researched. Nearby units can receive repairs without an explicit order.',
        '',
        'The replay packets confirm research, construction and return orders. The native bot logs supply completed building IDs, positions, unit IDs and health. Where ranges overlap, the nearest centre is a reference point and the specific centre responsible is uncertain. The source archive contains the analyses and the raw game logs.',
        '',
        '## What changed','',
        'The cannon converter now removes only weapon priorities. It preserves the original repair research entry and promotes the facility and its prerequisites ahead of later cannon upgrades. Trucks use normal construction rules. No units, research, extra power or centres were granted. The previous cannon build and the rocket build remain separate.',
        '',
        'These games test the corrected configuration on one map from one starting position. The previous single game without centres used another seed, so it cannot establish the size of a repair effect.',
        '',
        'Bot SHA-256 is '+sha(BOT)+'.']
    (OUT/'Report.md').write_text('\n'.join(report)+'\n',encoding='utf8')
    print('\n'.join(report[:22]))

def export():
    with zipfile.ZipFile(BOT) as z:
        js=z.read('multiplay/skirmish/rbot3.js')
        assert not z.testzip() and js==convert(baseline()).encode()==(OUT/'rbot3.js').read_bytes()
    rows=[];replays=[];jobs=[]
    folder=OUT/'replays'
    folder.mkdir(exist_ok=True)
    for n in range(1,11):
        slot=OUT/f'game{n:02d}'
        raw=read(slot/'native.json')
        r=read(slot/'audit.json')
        j=Path(raw['job'])
        assert n==raw['idx']==r['game']
        assert r['candidate']==sha(BOT)==raw['bot']==sha(j/'bot.wz')
        assert raw['opponent']=='original' and raw['opponent_js']==sha(SK/'bfc_trainer.js')
        assert r['limitMinutes']==90 and raw['replay']==r['replay']==sha(j/'match.wzrp')
        assert r['confirmedHealed']>=r['returnedHealed']>0 and r['repairOrders'][0]>0
        name=f"{n:02d}-T3-{r['t3']}-vs-BFC-{r['bfc']}-{label(r)}.wzrp".replace(' ','-')
        p=folder/name
        if not p.exists():shutil.copyfile(j/'match.wzrp',p)
        assert sha(p)==r['replay']
        rows.append(r);replays.append(p);jobs.append(j)
    assert len({r['replay'] for r in rows})==len(set(jobs))==10
    write_report(rows)
    with (OUT/'games.csv').open('w',encoding='utf8',newline='') as f:
        keys=['game','t3','bfc','result','seconds','limitMinutes','seed','kills','lost','structures','structuresLost',
              'tanks','cyborgs','firstRepairResearchMs','firstCentreMs','structuresCompleted','maxCentres',
              'confirmedHealed','returnedHealed','replay','candidate']
        writer=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore')
        writer.writeheader()
        for r in rows:writer.writerow(dict(r,result=label(r)))
    with zipfile.ZipFile(OUT/'Replays.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in replays:z.write(p,p.name)
        for k in ['Report.md','games.csv']:z.write(OUT/k,k)
        z.write(FIX/'maps/2c-RO_1v1Full_FIX.wz','maps/2c-RO_1v1Full_FIX.wz')
    with zipfile.ZipFile(OUT/'Source-and-logs.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in HERE.iterdir():
            if p.suffix in ('.py','.js'):z.write(p,'warzone-neural/t3_learning/generation2/'+p.name)
        z.write(PROJECT/'external_runner.py','warzone-neural/external_runner.py')
        for p in FIX.rglob('*'):
            if p.is_file() and p.suffix in ('.js','.json','.gdb','.wz'):
                z.write(p,'fixture/'+p.relative_to(FIX).as_posix())
        for p in [BASE,ROOT/'brain/candidate/model.json',ROOT/'brain/candidate/bot.wz',ROOT/'opponent-checksums.json',
                  RUN/'evaluation/lock.json',RUN/'candidate/bot.wz',TRAIN/'g3.json',TRAIN/'initial.json',
                  BOT,OUT/'rbot3.js',OUT/'Report.md',OUT/'games.csv']:
            z.write(p,'t3-bot/'+p.relative_to(ROOT).as_posix())
        for i,j in enumerate(jobs,1):
            slot=f'game{i:02d}'
            for name in ['engine.log','rbot3.0.log','outcome.json']:z.write(j/name,'logs/'+slot+'/'+name)
            for name in ['native.json','audit.json']:z.write(OUT/slot/name,'logs/'+slot+'/'+name)
    for archive in ['Replays.zip','Source-and-logs.zip']:
        with zipfile.ZipFile(OUT/archive) as z:
            assert not z.testzip()
            if archive=='Replays.zip':
                for p,r in zip(replays,rows):assert hashlib.sha256(z.read(p.name)).hexdigest()==r['replay']
    print([p.name for p in replays])
    print('Verified bot, frozen weights, opponent, results, ten replays and both archives.')

if __name__=='__main__':export()
