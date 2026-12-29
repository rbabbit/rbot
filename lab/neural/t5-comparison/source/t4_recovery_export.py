"""Archive verified results with the exact T4 Recovery package and raw game evidence."""
from t4_recovery_audit import *
def tm(s):
    if s is None:return '–'
    m,t=divmod(int(s),60)
    return f'{m}:{t:02d}'

def export(OUT=OUT,make=recovery_script,RUNS=RUNS):
    parent=OUT.parent if OUT.name=="reserve" else None
    BOT4=OUT/"T4.wz"
    baseline()
    rows=read(OUT/'games.json')
    assert len(rows)==RUNS and len({r['replay'] for r in rows})==RUNS
    assert sha(BOT4)==read(OUT/'lock.json')['package']
    assert (OUT/'t4.js').read_bytes()==make().encode()
    previous=[read(base/'T4-games.json') for base in (T4ROOT,T4)]
    sets=[('T4',previous[0]),('T4 revision 2',previous[1]),('T4 Recovery',rows)]
    total=lambda k:sum(x[k] for x in rows)
    if parent:
        sets[-1:]=[('Recovery, first test',read(parent/'games.json')),('Recovery, revised reserve rule',rows)]
    notes=['# T4 Recovery'+(' with revised reserves' if parent else ''),'',
      'T4 Recovery is a separate test bot. Keep the original T4 and revision 2 archives. Load only one of these packages at a time because they share the t4.js entry point.',
      '', 'Warzone 2100 4.7.0, RO_1v1Full_FIX, T1, Medium, full bases. T4 Cannon north, unchanged BFC Trainer Rox south. Each game had a 90-minute limit. These are independent headless engine games with different seeds. The sample does not establish a lasting change in win rate.',
      '', '| Build | W / L / D | Kills / losses | Buildings destroyed | Regroups | Follow-up attacks | Wins after regrouping |',
      '|---|---:|---:|---:|---:|---:|---:|']
    for name,batch in sets:
        a=aggregate(batch)
        resumed=sum(max(0,r['waves']-1) for r in batch)
        wins=sum(bool(r['regroup']) and r['result']=='Win' for r in batch)
        notes.append(f"| {name} | {a['wins']} / {a['losses']} / {a['draws']} | {a['kills']} / {a['lost']} | {a['buildings']} | {a['regroups']} | {resumed} | {wins} |")
    notes+=['','## What changed','',
      '- Launch decisions use healthy fighters, weapons, completed upgrades and gate pressure. The size of the visible enemy group alone cannot trigger a launch. The bot continues to recognise rockets after choosing its opening.',
      '- The old withdrawal required numerical superiority by the visible enemy even after severe attrition. In all eight prior retreats only 13–26 full-health equivalents remained in the combat group. The revised decision looks for sustained contact and declining friendly combat strength earlier. It does not score disappearing enemy units as kills.',
      '- The old rally counted fresh production. The new log tracks each original fighter by ID, including trips to a repair centre. A stalled return is distinguished from a completed one. The bot protects the gates during recovery and checks the rebuilt force against its earlier strength and recent pressure before another push.',
      '- The original opening, research and production options, firing controller and model parameters are retained. The new recovery rules are scripted. The neural policies ran with frozen weights and were checked against the recorded inputs. These games did not train the model.',
      '','## Individual engine results','',
      '| Replay | T4 / BFC | Result | Time | Kills / losses | Buildings destroyed | First push | Force at retreat | Across wall / outside at call | Follow-up attacks |',
      '|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in rows:
        i=r['game']
        notes.append(f"| [{i}](replays/Game-{i:02d}.wzrp) | {r['colour']} / {r['bfc']} | {r['result']} | {tm(r['seconds'])} | {r['kills']} / {r['lost']} | {r['structures']} | {tm(r['pushSec'])} | {r['withdrawHP'] or '–'} | {r['crossed']} / {r['sentHome']} | {r['secondAttacks']} |")
    notes+=['', '## Recovery evidence','',
       f"In {sum(bool(r['regroup']) for r in rows)} games the bot ordered a retreat. Across {total('regroup')} withdrawals, {total('crossed')} of {total('sentHome')} fighters originally beyond the line were subsequently observed at or behind it. Of those, {total('matchedMoves')} also had an earlier individual gate move confirmed in the replay. On follow-up pushes, {total('refire')} returning fighters received an accepted attack order.",
       '', 'Counts are per withdrawal. A fighter may be involved in more than one. Units already in the repair queue at withdrawal are outside the tracked combat group. Missing fighters are unconfirmed. A follow-up attack is a new launch decision. Accepted orders alone cannot establish hits or kills. The force at retreat is the sum of each active fighter’s fractional health, excluding the repair queue. Slash-separated numbers show successive withdrawals.',
       '', '## Checks','',
       f"All {RUNS} replays were checked against native game results, script identities, the map checksum, starting slots and recorded orders. The opening checks cover 15 trucks including the four original trucks, six gate tiles, the defensive line, four service trucks and five repair centres. The engine recorded {total('healed')} distinct fighters or workers with health increases near the same centre across consecutive snapshots, counted once per game.",
       '', f"Needle Gun research finished in {sum(bool(r['needle']) for r in rows)} games. The factories completed {total('needleComplete')} Needle tanks and {total('cyborgRail')} rail cyborgs. All 17 tank and cyborg options passed isolated factory tests, which check availability separately from actual match production.",
       '', 'See games.csv for exact times, gameNN/recovery.json for unit IDs and orders, and gameNN/evidence.json for research, production and attacks. The source archive contains the local evaluation scripts and native evidence. Reproduction requires the existing WSL engine and benchmark paths.',
       '', f"Package SHA-256 {sha(BOT4)}"]
    if parent:
        idx=notes.index('## Individual engine results')
        more=['## Follow-up decision','',
         'The first recovery test produced 11 follow-up attacks, all in losses. Returning units crossed the wall but each later attack required a smaller army. The reserve revision keeps the highest strength reached across attacks. It requires 80% of that strength in healthy fighters at home, with a target between 80 and 104 adjusted for available unit slots. It also requires a 12-second settling period, adequate weapon upgrades and a margin over recently observed gate pressure. When the enemy approaches, the defenders stand closer to the wall to reduce their range disadvantage. The control rules are fixed for this test.',
         '', 'All eleven understrength follow-up decisions from the first batch were rejected in isolated tests even with the settling period already satisfied. The three fresh matches below use the exact revised package. The first eight games are reported separately and do not score this package.','']
        for r in rows:
            path=OUT/f"game{r['game']:02d}"
            actions=read(path/'decisions.json')['assessed']
            peak=0
            for t,reason,a in actions:
                if not a['retry']:continue
                assert a['previous']>=peak
                peak=a['previous']
                if not reason:continue
                import math
                required=min(a['capacity'],max(80,min(104,math.ceil(.8*peak))))
                assert a['restored']>=12000 and a['home']>=max(required,math.ceil(1.65*a['recentGate']))
                more.append(f"- Game {r['game']} at {tm(t/1000)}. {a['home']} healthy fighters were home, with a minimum reserve of {required} and {a['recentGate']} recent gate contacts. The settling period lasted {a['restored']/1000:g} s before the order.")
            if r['regroup'] and r['secondAttacks']==0:
                more.append(f"- Game {r['game']} had a retreat and no second push. Peak healthy fighters recorded at home during recovery was {r['maxHome']}.")
        if not total('regroup'):
            more.append('None of the three fresh games triggered a retreat. The revised follow-up decision was only exercised on the earlier recorded states.')
        if not any(r['regroup'] and r['result']=='Win' for r in rows):
            more.append('No comeback win was observed with this package.')
        notes[idx:idx]=more+['']
    (OUT/'Report.md').write_text('\n'.join(notes)+'\n',encoding='utf8')
    replay=OUT/'Replays.zip'
    source=OUT/'Source-and-results.zip'
    with zipfile.ZipFile(replay,'w',zipfile.ZIP_DEFLATED) as z:
        z.write(FIX/'maps/2c-RO_1v1Full_FIX.wz','maps/2c-RO_1v1Full_FIX.wz')
        for x in ['Report.md','games.csv']:z.write(OUT/x,x)
        for r in rows:
            name=f"replays/Game-{r['game']:02d}.wzrp"
            assert sha(OUT/name)==r['replay']
            z.write(OUT/name,name)
    with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        def local(p):z.write(p,p.relative_to(PROJECT.parent).as_posix())
        for p in HERE.glob('*'):
            if p.suffix in ('.py','.js'):local(p)
        for p in [PROJECT/'external_runner.py',PROJECT/'AGENTS.md',PROJECT.parent/'AGENTS.md',
                PACKAGE,ROOT/'opponent-checksums.json',ROOT/'brain/candidate/bot.wz',CROWN/'fit.json',TRAIN/'initial.json',
                T4PKG,T4ROOT/'T4.wz',T4ROOT/'T4-games.json',T4/'T4-games.json',T4/'Bastion-audit.json',
                T4/'lock.json',T4ROOT/'checksums.json',BACKUP/'checksums.json']:
            local(p)
        for p in T4ROOT.glob('game*/decisions.json'):local(p)
        if parent:
            for p in [parent/'T4.wz',parent/'Report.md',parent/'games.json',parent/'games.csv',parent/'Source-and-results.zip']:
                local(p)
            for p in parent.glob('game*/decisions.json'):local(p)
        for p in OUT.rglob('*'):
            if 'reserve' in p.relative_to(OUT).parts: continue
            if p.is_file() and p.suffix in ('.js','.json','.wz','.csv','.md','.wzrp') and p.name!='checksums.json':local(p)
        for p in FIX.rglob('*'):
            if p.is_file() and p.suffix in ('.js','.gdb','.json','.wz'):
                z.write(p,'fixture/'+p.relative_to(FIX).as_posix())
        for r in read(OUT/'results.json'):
            for name in ['engine.log','t4.0.log','outcome.json']:
                z.write(Path(r['job'])/name,f"logs/game{r['idx']:02d}/"+name)
    for p in [source,replay,BOT4]:
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
        print(p.name,p.stat().st_size)
    save(OUT/'checksums.json',{p.name:sha(p) for p in [source,replay,BOT4,OUT/'Report.md',OUT/'games.csv']})

if __name__=='__main__':
    if sys.argv[1:]==['reserve']:
        from t4_reserve import TEST,COUNT,reserve_script
        export(TEST,reserve_script,COUNT)
    else:export()