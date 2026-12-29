"""Archive only the T3 exercise, frozen neural parent, scores and verified replays."""
from audit import audit,ar,ROOT,Path,zipfile,json
from experiment import BRAIN,HERE,SOURCE,check_source
import ast
def bundle():
    history=audit()
    assert len(history)==3
    check_source()
    base=HERE.parents[2]
    dst=ROOT/'T3-strategy-source-and-games.zip'
    files=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.js','.cjs','.md')]
    files+=[BRAIN/k for k in ('perception.js','policy.js','native.js','verify.py','data.py')]
    files+=[HERE.parent/'model.py',HERE.parent/'hour/arena_hour.py']
    files+=[HERE.parents[1]/f for f in ('train_external.py','train_research.py','credit.py','lab_options.py','external_runner.py')]
    files+=[SOURCE/n for n in ('model.json','bot.wz','results.json')]+list(SOURCE.glob('match-*.json'))
    files+=[ROOT.parent/'opponent-checksums.json',ROOT.parent/'t3-bot.wz']
    files+=[p for p in ROOT.rglob('*') if p.is_file() and p.suffix in ('.md','.json','.wz','.js')]
    for p in files:
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf8'))
    archive={p.relative_to(base).as_posix():p for p in files}
    for record in history:
        prefix='evidence/'+record['version']+'/'
        for name in ['rbot3.0.log','match.wzrp','outcome.json','engine.log']:
            archive[prefix+name]=Path(record['job'])/name
    with zipfile.ZipFile(dst,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for name,path in archive.items():
            z.write(path,name)
        z.writestr('SHA256SUMS.txt',''.join(ar.sha(p)+'  '+n+'\n' for n,p in archive.items()))
    with zipfile.ZipFile(dst) as z:
        assert z.testzip() is None
        for row in history:
            assert z.read('t3-bot/strategy/'+row['version']+'/bot.wz')==(Path(row['job'])/'bot.wz').read_bytes()
            assert z.read('evidence/'+row['version']+'/match.wzrp')==(Path(row['job'])/'match.wzrp').read_bytes()
    print(dst,dst.stat().st_size)
if __name__=='__main__':bundle()