"""Create a portable review bundle after successful independent verification."""
from verify import *
from collections import Counter
def plain(r):
    return {'winner':'Win','loser':'Loss','contender':'Draw','draw':'Draw'}[r['result']]
def label(row):
    if row['opponent']=='teacher':return 'BFC with logging'
    if row['opponent']=='original':return 'Original BFC'
    return 'T3 '+Path(row['opponent']).parent.name
def record(group):
    c=Counter(plain(r) for r in group)
    return str(c['Win'])+' W / '+str(c['Loss'])+' L / '+str(c['Draw'])+' D'
def main():
    reports,alts=verify_all()
    save(RUN/'verification.json',reports)
    rows=read(TRAIN/'memory.json')+read(RUN/'evaluation/results.json')
    init=read(TRAIN/'imitation.json')
    dir=RUN/'delivery'
    dir.mkdir(exist_ok=True)
    bot=RUN/'candidate/bot.wz'
    shutil.copyfile(bot,dir/'T3-Generation-2.wz')
    assert sha(bot)==sha(dir/'T3-Generation-2.wz')
    seeds={r['seed'] for r in reports[8:]}
    seed_note=(f"Games 9 and 10 shared starting seed {reports[8]['seed']}. They are two runs of the same scenario."
               if len(seeds)==1 else 'Games 9 and 10 used different starting seeds.')
    head=['# T3 Generation 2 trial','',
      'Warzone 2100 version 4.7.0 on RO_1v1Full_FIX with full bases, tech level 1 and Medium difficulty. Each replay header and engine report confirms the 90-minute cap.','',
      'In the replays, T3 is Player in slot 0 at the north end of the map. Its opponent starts in slot 1 at the south end. Parent is BFC with training logs enabled. SelfPlay is an earlier T3 build.','',
      '**Held-out evaluation** — '+record(reports[8:])+' against the unmodified BFC Trainer Rox fixture. The candidate and training files were hashed before the two games and checked again afterwards.','',
      'The engine assigned '+str(len({r['seed'] for r in reports}))+' starting seeds across the ten games. Training and evaluation used separate seeds. '+seed_note,'',
      '**Training** — '+record(reports[:8])+' over four self-play and four instrumented BFC games. Only these eight new games could enter experience memory.','',
      '| Game | Phase | Opponent | Result | Time | Units killed / lost | Structures killed / lost |',
      '|---:|---|---|---|---:|---:|---:|']
    with (dir/'games.csv').open('w',encoding='utf8',newline='') as handle:
        for r,v in zip(rows,reports):
            phase=r.get('stage','evaluation')
            head.append('| {} | {} | {} | {} | {}m {:02d}s | {} / {} | {} / {} |'.format(
                r['idx'],phase,label(r),plain(v),v['seconds']//60,v['seconds']%60,v['kills'],v['lost'],v['structures'],v['structuresLost']))
            rec={**v,'stage':phase,'opponent':label(r),'result':plain(v),'job':r['job'],'replay_sha256':r['replay'],'bot_sha256':r['bot']}
            del rec['policyChange']
            rec['productionOrders']=json.dumps(rec['productionOrders'],sort_keys=True)
            if r['idx']==1:
                writer=csv.DictWriter(handle,fieldnames=list(rec))
                writer.writeheader()
            writer.writerow(rec)
    head+=['','## Learning and scripted behaviour','',
      f"Imitation used {len(init['sources'])} archived wins by BFC from the earlier series. It inferred {init['high']['examples']:,} production windows and {init['low']['examples']:,} tactical labels from replay commands. The labels approximate intention. The internal choices of an uninstrumented bot cannot be recovered from a replay.",
      '',
      'T3 uses its original frozen 32-output encoder and two new trainable neural networks. The strategy network chooses anti-armour, siege or combined arms every 30 game seconds. It influences production, target selection and research. The tactical network receives that decision and scores movement, patrol and withdrawal every 500 ms. Native repair, sensor, collision and eligibility rules can override a choice.',
      '',
      'The candidate reuses the BFC information, logistics, production and combat routines, including global enemy enumeration. This grants information beyond normal fog of war. The rocket doctrine, research tables and safety rules supply a substantial scripted baseline. The result does not isolate the benefit of the networks or the timer.',
      '',
      'The curriculum uses full native matches throughout. Games 1 and 2 train combat with combined arms fixed. Games 3–5 add strategic learning and mixed opposition. Games 6–8 emphasise the terminal result. Only training wins by the instrumented opponent are used as additional teacher demonstrations.',
      '',
      '| Update | Tactical decisions trained | Strategic decisions trained | Alternative estimates |',
      '|---|---:|---:|---:|']
    for g in ('g1','g2','g3'):
        u=read(TRAIN/(g+'.update.json'))
        head.append(f"| {g} | {u['low']['decisions']} | {u.get('high',{}).get('decisions',0)} | {u['counterfactuals']} |")
    head+=['','The policy gradient uses discounted returns and an action-value baseline. The critics also fit earlier recorded training experiences. Rewards include changes in health-weighted forces and infrastructure, movement towards the enemy, and the final engine result. Reinforcements can affect those intermediate measurements.',
        '',f"The {len(alts)} alternative-action comparisons use estimates from earlier checkpoints. Each predicts the difference in return between a recorded decision and an unplayed alternative. These predictions have limited data and were never tested by replaying the alternative.",
        '','## Checks and limits','',
        'Every replay has a distinct verified digest. The audit compared game results, production, research and 500 ms decisions with engine logs and decoded actual order packets. Evaluation used the highest scoring actions and did not change the model, memory or training files.',
        '']
    for k in ['high','low']:
        a=[v['policyChange'][k] for v in reports[8:]]
        selections=sum((Counter(v['topCounts']) for v in a),Counter())
        name='Strategic' if k=='high' else 'Tactical'
        distribution=', '.join(f"{key} {selections[key]:,}" for key in ACTIONS[k])
        head.append(f"**{name} choices** — {distribution}. The final network chose differently from the initial imitation model on {sum(z['differentGreedy'] for z in a):,} of {sum(z['samples'] for z in a):,} identical recorded inputs.")
        head.append('')
    head+=['These counts describe network choices before the engine rules apply. The replay files record the resulting orders. Production counts below include requests that might have been interrupted before a unit was built.','']
    for v in reports[8:]:
        orders=Counter(v['productionOrders'])
        head.append(f"- Game {v['game']} issued {sum(orders.values())} production orders. The three most common were "+', '.join(f'{k} ({n})' for k,n in orders.most_common(3))+'.')
    head+=['','Two held-out games cannot establish a reliable win rate. Generalisation to other maps, start positions, opponents and mobile builds remains untested.','',
      '## Files','',
      'The WZ archive is the exact candidate used for games 9 and 10. The replay archive contains all ten matches. The source archive includes the implementation, instrumented training opponent, weights, experience arrays and detailed verification results. The harness expects the existing Windows and WSL fixture paths. The archive excludes the Warzone executable and training installations.','',
      'Candidate SHA-256 is '+sha(bot)+'.']
    (dir/'Report.md').write_text('\n'.join(head)+'\n',encoding='utf8')
    with zipfile.ZipFile(dir/'Replays.zip','w',zipfile.ZIP_DEFLATED) as z:
        for r,v in zip(rows,reports):
            short=label(r).replace(' ','-')
            z.write(Path(r['job'])/'match.wzrp',f"{r['idx']:02d}-{short}-{plain(v)}.wzrp")
            if r['idx']>8:
                replay=dir/f"T3-vs-Original-BFC-Game{r['idx']:02d}.wzrp"
                shutil.copyfile(Path(r['job'])/'match.wzrp',replay)
                assert sha(replay)==r['replay']
        z.write(dir/'games.csv','games.csv')
        z.write(FIX/'maps/2c-RO_1v1Full_FIX.wz','maps/2c-RO_1v1Full_FIX.wz')
    with zipfile.ZipFile(dir/'Source-and-training.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(HERE.glob('*')):
            if p.suffix in ('.py','.js','.md'):z.write(p,'warzone-neural/t3_learning/generation2/'+p.name)
        z.write(PROJECT/'external_runner.py','warzone-neural/external_runner.py')
        z.write(FIX/'tests/test.json','fixture/tests/test.json')
        z.write(FIX/'local.gdb','fixture/local.gdb')
        z.write(FIX/'maps/2c-RO_1v1Full_FIX.wz','fixture/maps/2c-RO_1v1Full_FIX.wz')
        z.write(ROOT/'opponent-checksums.json','t3-bot/opponent-checksums.json')
        for p in sorted(SK.rglob('*')):
            if p.is_file():z.write(p,'fixture/multiplay/skirmish/'+p.relative_to(SK).as_posix())
        for p in [ROOT/'brain/candidate/bot.wz',ROOT/'brain/candidate/model.json',ROOT/'battlefield-1000/memory.json',
                  ROOT/'battlefield-1000/match498/bot.wz',ROOT/'battlefield-1000/match1000/bot.wz']:
            z.write(p,'t3-bot/'+p.relative_to(ROOT).as_posix())
        for p in sorted(RUN.rglob('*')):
            if p.is_file() and dir not in p.parents:z.write(p,'t3-bot/'+p.relative_to(ROOT).as_posix())
        for r in rows:
            job=Path(r['job'])
            for s in ['rbot3.0.log','opponent.1.log','engine.log','outcome.json']:
                if (job/s).exists():z.write(job/s,f"logs/game{r['idx']:02d}/{s}")
            if r['idx']==3:z.write(job/'opponent.js','instrumented/Parent.js')
        z.write(dir/'Report.md','Report.md')
    for file in dir.glob('*.zip'):
        with zipfile.ZipFile(file) as z:assert not z.testzip()
    print('Training',record(reports[:8]),'evaluation',record(reports[8:]))
    print('\n'.join(head[-11:-5]))
    print([(p.name,p.stat().st_size) for p in dir.iterdir()])
if __name__=='__main__':main()
