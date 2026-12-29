"""Summarise observed native decisions. Never fit or adjust the model here."""
from command_audit import *

def evidence(rows):
    engines=[read(OUT/f"game{r['game']:02}/evidence.json") for r in rows]
    crews=[read(OUT/f"game{r['game']:02}/engineering.json")['summary'] for r in rows]
    strategy=[read(OUT/f"game{r['game']:02}/strategic.json") for r in rows]
    total=lambda k:sum(s[k] for s in crews)
    assert all(s['crew']==4 and s['firstArmyOrder']>=s['release'] for s in crews)
    sections=['','## What happened at the front','',
        'Counts below are total surviving units on each side, including replacements and support units. They come from engine snapshots at the first main attack and 120 seconds later. A dash means the game ended before that observation.',
        '', '| Game | Outcome | T4 / BFC at launch | T4 / BFC after 120s | Fresh super cyborgs at launch | Power at end |',
        '|---|---|---:|---:|---:|---:|']
    def counts(t,b):
        return '–' if t is None else f'{t} / {b}'
    for r,s in zip(rows,strategy):
        superb=s['launch'][0][2]['superBorg'] if s['launch'] else '–'
        sections.append(f"| {r['game']} | {r['result']} | {counts(r['ourUnits'],r['enemyUnits'])} | {counts(r['units120'],r['enemy120'])} | {superb} | {r['powerBalance']} |")
    for outcome in ['Win','Loss','Draw']:
        sub=[r for r in rows if r['result']==outcome]
        if not sub:continue
        observed=[r for r in sub if r['units120'] is not None]
        sections.extend(['',f"{outcome} group ({len(sub)} games). T4 was ahead in units two minutes into the first attack in {sum(r['units120']>r['enemy120'] for r in observed)} of {len(observed)} observed cases. It ended with zero power in {sum(r['powerBalance']==0 for r in sub)} of {len(sub)}. Needle tanks appeared in {sum(r['needleComplete']>0 for r in sub)} of {len(sub)}. These are associations and can reflect match duration."])
    if OUT!=INITIAL:
        # Replay the actual JS selector against the recorded inputs. Switch off just
        # the capacity clause, then just the forecast. These are local decisions.
        with zipfile.ZipFile(BOT) as z:src=z.read(ENTRY).decode()
        function=src[src.index('function optionsFor('):src.index('function fate(')]
        calls=[s['launch'][0] for s in strategy]
        js=function+'\nconst x='+json.dumps(calls)+""";
console.log(JSON.stringify(x.map(([time,reason,a,margin,forecast])=>({
 time,reason,a,forecast,actual:optionsFor(a,forecast)[0],withoutCapacity:optionsFor({...a,atCapacity:false},forecast)[0],
 withoutForecast:optionsFor(a,0)[0],fresh:a.fresh,upgraded:a.upgraded,superBorg:a.superBorg,assault:a.assault
}))));"""
        trace=json.loads(subprocess.run(['node','-'],input=js,encoding='utf8',capture_output=True,check=True).stdout)
        assert all(d['actual']==d['reason'] for d in trace)
        save(OUT/'launch-check.json',trace)
        cap=sum(not d['withoutCapacity'] for d in trace)
        pred=sum(d['withoutForecast']!=d['actual'] for d in trace)
        sections.extend(['','## First attack decision audit','',
            f"Replaying the packaged optionsFor function at the actual first attack, disabling the capacity condition would have held {cap} of {len(trace)} attacks at that instant. Setting the strength forecast to zero changed {pred} of the decisions. The capacity rule permits an attack when the bot is within five slots of its unit limit, has the second cannon loader upgrade and has seven healthy assault tanks or super cyborgs combined, subject to the remaining safety and strength checks. It can therefore bypass the normal requirement for a substantial upgraded force. See launch-check.json for all inputs used in this comparison.",
            '', 'All three wins came from attacks launched between 12:08 and 12:46. The five losses started their main attacks between 14:03 and 16:51. In game 4, Yellow fell behind Black, brought all 60 tracked fighters back to the defensive line, then attacked again at 16:29 and won. These observations cannot establish that attacking earlier would have won the other games.'])
        assert [r['game'] for r in rows if r['result']=='Win']==[4,5,6] and rows[3]['crossed']==rows[3]['sentHome']==60
    proposals=Counter()
    for s in strategy:proposals.update(s['plans'])
    sections+=['','## Which decisions varied','',
        f"1.5-second planning samples by proposal include {', '.join(k+' '+str(v) for k,v in proposals.most_common())}. The bot still follows an explicit Cannon opening and research priorities. The neural forecast is one input to the later rules. Its weights were fixed before the first match.",
        '', '| Game | First attack reason | Light cannons built | Twin assault cannons built | Forecast changed launch advice | Forecast changed fight advice | Recycling orders |',
        '|---|---|---:|---:|---:|---:|---:|']
    for r,s in zip(rows,strategy):
        why=s['launch'][0][1] if s['launch'] else 'Held'
        sections.append(f"| {r['game']} | {why} | {r['light']} | {r['launchTanksTwin']} | {r['changedReadiness']} | {r['changedRisk']} | {r['retired']} |")
    sections+=['','Weapon counts in this table run up to the first main attack. Recycling counts cover orders logged over the whole game. No recycling credit is added to enemy kills.', '','## Native production and engineering','',
        f"All {len(rows)} starts reached 15 trucks including starting units and assigned four builders to repairs. The first combat factory order came at or after the engineering release in every match. All five repair centres were observed in {sum(bool(s['fiveReady']) for s in crews)} games. The logs recorded {total('retreatsObserved')} truck retreats and {total('workersResumed')} instances of resumed work. The engine observations recorded {total('healed')} units recovering health.",
        '', '| Weapon | Games researched | Factory orders | Completed | Attack orders |','|---|---:|---:|---:|---:|']
    for w in engines[0]['milestones']:
        records=[s['milestones'][w] for s in engines]
        sections.append(f"| {w} | {sum(bool(e['researched']) for e in records)} | {sum(e['orders'] for e in records)} | {sum(e['completed'] for e in records)} | {sum(e['attackOrders'] for e in records)} |")
    sections+=['','Attack orders count commands, including retargeting. Kills and losses use the engine score. The production counts cover each complete match.',
         '', '## Forecast performance during play', '',
         '| Phase | Samples | Model error | Error assuming no change | Mean predicted change | Mean actual change |',
         '|---|---:|---:|---:|---:|---:|']
    sampleGroups={'Before first attack':[],'First 120 seconds of attack':[],'Later':[]}
    for s in strategy:
        start=s['launch'][0][0] if s['launch'] else float('inf')
        for q in s['forecast']:
            key='Before first attack' if q[0]<start else 'First 120 seconds of attack' if q[0]<start+120000 else 'Later'
            sampleGroups[key].append(q)
    for name,samples in sampleGroups.items():
        if not samples:continue
        _,p,y,a,b=np.mean(samples,axis=0)
        sections.append(f'| {name} | {len(samples)} | {a:.2f} | {b:.2f} | {p:+.2f} | {y:+.2f} |')
    sections+=['','Each prediction is grouped by when it was made. The 30-second windows overlap. They measure forecast quality within these matches and are not independent games.']
    return sections
