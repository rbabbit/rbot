"""Create a local experiment snapshot. No changes to the Lab or opponent."""
from report import HERE,ROOT,ar,run,labels,Path,zipfile,hashlib,json
from match import ZIP,SOURCE
import ast,shutil
def bundle():
    run()
    from results import page
    page()
    ar.check()
    assert ar.sha(ZIP)==SOURCE
    target=ROOT/'Dumbot-Cannon-25-games.zip'
    top=HERE.parents[2]
    brain=HERE.parent/'brain'
    files=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.js','.cjs','.md')]
    files+=[brain/f for f in ['data.py','fit.py','experience.py','perception.js']]
    files+=[HERE.parent/'hour/arena_hour.py',HERE.parent/'model.py']
    files+=[HERE.parents[1]/f for f in ['external_runner.py','train_external.py','train_research.py','credit.py','lab_options.py']]
    files+=[ROOT.parent/'opponent-checksums.json',ROOT.parent/'brain/archive/jobs.json',ROOT.parent/'brain/archive/evidence.json',
            ROOT.parent/'brain/candidate/model.json',ROOT.parent/'learning/round2/model.json']
    files+=[p for p in ROOT.rglob('*') if p.is_file() and p.suffix in ('.md','.csv','.wz','.js','.json')]
    archive={p.relative_to(top).as_posix():p for p in files}
    archive['inputs/'+ZIP.name]=ZIP
    for label in labels:
        for i,r in enumerate(sorted(ar.rows(label),key=lambda r:r['start']),1):
            job=Path(r['job'])
            for name in ['match.wzrp','outcome.json','engine.log','rbot3.0.log']:
                archive[f'matches/{label}/{i:02}-{job.name}/{name}']=job/name
    for p in files:
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf8'))
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for name,path in archive.items():z.write(path,name)
        z.writestr('SHA256SUMS.txt',''.join(ar.sha(p)+'  '+n+'\n' for n,p in archive.items()))
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None and sum(k.endswith('.wzrp') for k in z.namelist())==25
        assert z.read('t3-bot/cannon25/updated/bot.wz')==(ROOT/'updated/bot.wz').read_bytes()
    print(target,target.stat().st_size)
if __name__=='__main__':bundle()