"""Archive only this experiment, its inputs and the three new verified match traces."""
from pathlib import Path
from data import ROOT,HERE,BASE,ar
from zipfile import ZipFile,ZIP_DEFLATED
import ast,hashlib,json

def bundle():
    ar.check()
    app=HERE.parent.parent
    top=app.parent
    evidence=[]
    games=[]
    for label in ['initial','candidate']:
        records=ar.rows(label)
        outcomes=ar.read(ROOT/label/'results.json')
        assert len(records)==len(outcomes)==(1 if label=='initial' else 2)
        for record,item in zip(records,outcomes):
            folder=Path(record['job'])
            assert record['score']==item['score'] and item['job']==folder.name
            assert item['replay']==ar.sha(folder/'match.wzrp')
            assert ar.sha(folder/'bot.wz')==record['package']==ar.sha(ROOT/label/'bot.wz')
            games.append(item)
            for name in ('engine.log','rbot3.0.log','outcome.json','match.wzrp'):
                evidence.append(folder/name)
    original=ROOT.parent/'t3-bot.wz'
    control=list((ROOT.parent/'hour/control').glob('match-*.json'))
    assert len(control)==5
    baseline=[ar.read(p) for p in control]
    for r in baseline:
        folder=Path(r['job'])
        assert r['package']==ar.sha(original)
        assert r['score']==ar.credit.native_score(folder,ar.read(folder/'outcome.json'))
    def line(rows):
        kills=sum(r['score']['kills'] for r in rows)
        lost=sum(r['score']['droidsLost'] for r in rows)
        return f'{kills} kills / {lost} losses ({kills/lost:.3f})'
    report=['# t3-bot results','',
      'Three new local headless matches against the existing BFC fixture, all losses. The original t3-bot remains in place.',
      '','| Game | Package | Game time | Enemy units destroyed | Own units lost | Structures destroyed | Delayed checks |',
      '|---|---|---:|---:|---:|---:|---:|']
    for i,r in enumerate(games,1):
        sc=r['score']
        report.append(f"| {i} | {r['version']} | {r['seconds']//60}m {r['seconds']%60:02d}s | {sc['kills']} | {sc['droidsLost']} | {sc['structureKills']} | {r['feedback']} |")
    report+=['','## Comparison','','Updated candidate over two games, '+line(games[1:])+'.',
             'Original t3-bot over five earlier games, '+line(baseline)+'.',
             'These are different matches and small samples. There is no evidence yet to replace the original.',
             '','## What changed','',
             'The first run favoured movement and lost heavily. I changed the objective to avoid double-counting survival, added an action prior weighted by historical combat results, and fitted the four forecasters to the first match with historical replay. The last two games used the same frozen package. The effects of training and the code change cannot be separated here.',
             '','The candidate made the following changes to the action it would otherwise have picked with the same random draw.',
             '','| Choice | Forecasts | Changed | Changed and confirmed complete |','|---|---:|---:|---:|']
    for h in ('plan','lab','tank','borg'):
        total=lambda key:sum(r[key].get(h,0) for r in games[1:])
        report.append(f"| {h} | {total('forecasts')} | {total('changed')} | {total('changed_completed') if h!='plan' else 'Group preference'} |")
    report+=['','At 168 seconds in game 2 the forecasts switched the factory choice from MG2Mk1 to Rocket-Pod. The factory delivered the rocket vehicle at 187.6 seconds. In game 3 at 13.5 seconds the choice changed in the other direction. The machine gun vehicle arrived at 26.7 seconds. These are observed decisions. They do not establish which weapon was best.',
      '', 'The first trial produced 29,285 accepted movement orders. Repeated orders are counted individually. The candidate used 830 and 4,857 in the later games. It also issued scout and attack commands. Both games recorded native movement, firing, return-to-repair orders, research completions, and vehicle and cyborg deliveries.',
      '', 'In the held-out diagnostics, shuffling actions raised casualty forecast error from 4.77 to 5.41 for plans and from 7.38 to 7.48 for vehicle production. The weapon signal is weak. Many decisions share outcome windows. These are observational forecasts, not estimates of what would have happened had another option been chosen.',
      '', 'See diagnostics.json, metrics.json and results.json under candidate for measurements. Detailed per-match logs and native replays are included in the archive.']
    (ROOT/'results.md').write_text('\n'.join(report)+'\n',encoding='utf8')
    src=[p for p in HERE.iterdir() if p.suffix in ('.js','.cjs','.py','.md')]
    src+=[HERE.parent/'model.py',HERE.parent/'hour/arena_hour.py']
    src+=[app/name for name in ['train_external.py','external_runner.py','lab_options.py','train_research.py','credit.py']]
    for p in src:
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf8'))
    contents=src+control+[BASE,original,ROOT.parent/'opponent-checksums.json',ROOT/'results.md']
    for folder in ('archive','initial','candidate'):
        contents.extend(p for p in (ROOT/folder).iterdir() if p.suffix in ('.wz','.json'))
    name=ROOT/'t3-brain-source-and-games.zip'
    with ZipFile(name,'x',ZIP_DEFLATED) as z:
        for p in contents:z.write(p,p.relative_to(top).as_posix())
        for p in evidence:z.write(p,'matches/'+p.parent.name+'/'+p.name)
        z.writestr('SHA256SUMS.txt',''.join(ar.sha(p)+'  '+p.relative_to(top).as_posix()+'\n' for p in contents))
    with ZipFile(name) as z:
        assert z.testzip() is None
        assert z.read('t3-bot/brain/candidate/bot.wz')==(ROOT/'candidate/bot.wz').read_bytes()
        assert sum(s.endswith('.wzrp') for s in z.namelist())==3
    print(name,name.stat().st_size)
    print('\n'.join(report[0:22]))
if __name__=='__main__':bundle()