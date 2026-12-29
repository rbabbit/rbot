"""Package the frozen benchmark, measured outcomes and reproducible training samples."""
from command_audit import *
from command_evidence import evidence
from t4_recovery import TRAIN,CROWN,PACKAGE
from statistics import median

def clock(seconds):
    if seconds is None:return '–'
    m,s=divmod(int(seconds),60)
    return f'{m}:{s:02}'
def export():
    preflight()
    rows=read(OUT/'games.json')
    assert len(rows)==N
    bases=read(T4ROOT/'T4-games.json')
    oldtimings=[power(r)[0] for r in read(T4ROOT/'results.json')]
    total=lambda name:sum(r[name] for r in rows)
    errors=[];mix=Counter()
    for r in rows:
        data=read(OUT/f"game{r['game']:02}/strategic.json")
        errors.extend(data['forecast']);mix.update(data['plans'])
    err,baselineErr=np.mean(np.asarray(errors)[:,3:5],axis=0)
    fitReport=read(OUT/'fit.json')
    a=fitReport['train'];b=fitReport['validation']
    current=aggregate(rows)
    summary=dict(first=aggregate(bases),candidate=current,mae=err,unchanged=baselineErr,frames=len(errors),
          plans=mix,affectedRisk=total('changedRisk'),affectedLaunch=total('changedReadiness'),originalPower=oldtimings)
    save(OUT/'summary.json',summary)
    print(summary)
    diagnostic=OUT==INITIAL
    status=('Diagnostic run only. Training used home X instead of home Y for one of 12 forecast inputs. Games 1 and 2 also shared seed 897056853. All eight results are shown for transparency. This package is superseded and excluded from the corrected benchmark.' if diagnostic else
        'Keep original T4 as the recommended build. The new bot lost five of eight matches and had a worse kill-to-loss ratio. The distance feature uses home Y in both the training reader and the live controller. Two synthetic observations passed all 12 cross-language input checks. The earlier diagnostic build went 4–4 with a feature mismatch and one duplicated starting seed. Its matches are excluded from this score and from training.')
    notes=['# T4 Command','',status,'',
      'This is a separate Warzone 2100 skirmish AI package. Load only one T4 package at a time as they share the t4.js entry point. The tested T4 and its original wins remain in separate archives.',
      '', '## Native results against BFC Trainer Rox','',
      'Warzone 2100 4.7.0, RO_1v1Full_FIX, Medium, T1, full bases, 90 game minutes. T4 started north. BFC started south. The original T4 results use different seeds. Each row reports all games of that build. This comparison cannot establish a general win rate or attribute a result to one change.',
      '', '| Build | Wins | Losses | Draws | Kills / losses | Buildings destroyed | First power upgrade, median |',
      '|---|---:|---:|---:|---:|---:|---:|']
    def mid(values):
        vals=[v for v in values if v is not None]
        return clock(median(vals))+' ('+str(len(vals))+'/'+str(len(values))+')' if vals else '–'
    for label,batch,times in [('Original T4',bases,oldtimings),('T4 Command',rows,[r['ourPowerSec'] for r in rows])]:
        x=aggregate(batch)
        notes.append(f"| {label} | {x['wins']} | {x['losses']} | {x['draws']} | {x['kills']} / {x['lost']} | {x['buildings']} | {mid(times)} |")
    notes+=['','The power-upgrade median includes completed upgrades only. The count in parentheses shows how many games reached it.',
       '', '| Replay | T4 / BFC | Result | Duration | Power upgrade | First attack | Kills / losses | Buildings destroyed | Needle tanks built |',
       '|---|---|---|---:|---:|---:|---:|---:|---:|']
    for r in rows:
        i=r['game']
        notes.append(f"| [{i}](replays/Game-{i:02}.wzrp) | {r['colour']} / {r['bfc']} | {r['result']} | {clock(r['seconds'])} | {clock(r['ourPowerSec'])} | {clock(r['pushSec'])} | {r['kills']} / {r['lost']} | {r['structures']} | {r['needleComplete']} |")
    notes+=['','## Decision system','',
       'A shared plan updates every 1.5 game seconds. It keeps short-term contact memory, measures the mix of threats, and estimates changes in fighting strength. The research scheduler walks the installed multiplayer prerequisite graph. It weighs power, armour, weapons and production needs. Tank and cyborg factories share the spending budget. They check the enemy weapon mix against the engine’s propulsion modifiers. The two wings now flank as part of the attack. The main force can cover the front, withdraw or renew its push.',
       '', 'The 15-truck opening, defensive line, repair crew, original neural weights and established firing and movement routines were retained. The old one-time strategy choice and independent launch and raid rules were replaced. The original high-level network still influences specialist weapons and follow-on research. The original low-level network influences repairs and attacks. New decisions combine a learned forecast with explicit rules. The new model does not choose every action.',
       '',f"The planner changed its proposed priority {total('planChanges')} times. Completed light cannon counts by first attack were {', '.join(str(r['light']) for r in rows)} in game order. A change in proposal can still leave the same weapon at the top of the available list. The factories completed {total('needleComplete')} Needle tanks and {total('cyborgRail')} rail cyborgs. Advanced designs that were never produced have only isolated eligibility checks.",
       '',f"The games included {total('regroup')} withdrawals. Of {total('sentHome')} active fighters beyond the wall at those calls, {total('crossed')} were seen back at the wall or inside the base. There were {total('secondAttacks')} follow-up launches. Games won after a withdrawal numbered {sum(bool(r['regroup']) and r['result']=='Win' for r in rows)}. These counts track original IDs per withdrawal and exclude new production.",
       '', '## Learning evidence','',
       f"The new model forecasts the 30-second change in the sum of armed units’ health fractions, including production and repairs. The input contains friendly forces and their recent trend, available power, factories, and visible contacts. It learned from {a['n']:,} snapshots in {a['games']} prior Cannon training games. Archival validation used {b['n']:,} snapshots in {b['games']} different games. Both sets came from earlier training data. The games were mostly losses. The training objective is prediction of future strength. It does not reward imitation of the losing side.",
       '', '| Data | Mean absolute forecast error | Error assuming no change |','|---|---:|---:|',
       f"| Held-out archive | {b['mae']:.2f} | {b['current']:.2f} |",f"| New games | {err:.2f} | {baselineErr:.2f} |",
       '',f"Errors are in full-health unit equivalents. All {len(errors):,} eligible forecast samples from the new games were measured without updating the model. The last 30 seconds of each match have no future label. At sampled decisions the forecast changed {total('changedReadiness')} launch recommendations and {total('changedRisk')} combat recommendations compared with zero predicted change. These are decision comparisons at identical inputs. No alternative match was simulated. A recommendation can be superseded by a safety check before it produces an order.",
       '', '## Verification and scope','',
       'The audit checks the actual package, fixture, opponent files, starting positions, replay seeds, hashes, engine scores, research packets, orders, completed builds and model outputs. The armament tests separately exercised ten tank options and seven cyborg options, including deliberately missing components. The test covers this single start, map, ruleset and opponent.',
       '', 'The source archive includes the standalone AI, its decision modules, frozen predictor, training samples, validation split, fixture, source hashes, native logs and replay evidence. Each game folder includes strategic.json for the decisions, evidence.json for orders and completion, and recovery.json for returned unit IDs. The local rebuild and audit scripts use the original workspace, pinned archives, engine and WSL runner.',
       '',f"Tested package SHA-256 {sha(BOT)}"]
    i=notes.index('## Verification and scope')
    difference='lower' if err<baselineErr else 'higher'
    notes[i:i]=[f'The average live error was {difference} than the no-change estimate. The weights stayed frozen. No win can be attributed to the predictor alone.',*evidence(rows),'']
    (OUT/'Report.md').write_text('\n'.join(notes)+'\n',encoding='utf8')
    replays=OUT/'Replays.zip';full=OUT/'Source-and-results.zip'
    with zipfile.ZipFile(replays,'w',zipfile.ZIP_DEFLATED) as z:
        for name in ['Report.md','games.csv']:z.write(OUT/name,name)
        z.write(FIX/'maps/2c-RO_1v1Full_FIX.wz','maps/2c-RO_1v1Full_FIX.wz')
        for r in rows:
            n=f"replays/Game-{r['game']:02}.wzrp"
            assert sha(OUT/n)==r['replay']
            z.write(OUT/n,n)
    with zipfile.ZipFile(full,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        def local(p):z.write(p,p.relative_to(PROJECT.parent).as_posix())
        for p in HERE.iterdir():
            if p.suffix in ('.py','.js'):local(p)
        for p in [PROJECT/'external_runner.py',PROJECT/'AGENTS.md',PROJECT.parent/'AGENTS.md',PACKAGE,TRAIN/'initial.json',
             ROOT/'opponent-checksums.json',ROOT/'brain/candidate/bot.wz',CROWN/'fit.json',T4ROOT/'T4.wz',T4/'T4.wz',TEST/'T4.wz',
             T4ROOT/'T4-games.json',T4/'T4-games.json',TEST.parent/'games.json',TEST/'games.json',T4/'Bastion-audit.json',T4ROOT/'checksums.json']:
            local(p)
        if not diagnostic:
            for name in ['games.json','Report.md','lock.json','training.npz','sources.json','model.json','T4.wz']:
                local(INITIAL/name)
        for p in OUT.rglob('*'):
            if p.is_file() and p.suffix in ('.py','.js','.json','.wz','.csv','.md','.wzrp','.npz') and p.name!='checksums.json':local(p)
        for p in FIX.rglob('*'):
            if p.is_file() and p.suffix in ('.js','.gdb','.json','.wz'):z.write(p,'fixture/'+p.relative_to(FIX).as_posix())
        for r in read(OUT/'results.json'):
            for name in ['engine.log','t4.0.log','outcome.json']:
                z.write(Path(r['job'])/name,f"logs/game{r['idx']:02d}/"+name)
    for p in [BOT,full,replays]:
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
        print(p.name,p.stat().st_size)
    save(OUT/'checksums.json',{p.name:sha(p) for p in [BOT,full,replays,OUT/'Report.md',OUT/'games.csv',OUT/'model.json']})
if __name__=='__main__':export()