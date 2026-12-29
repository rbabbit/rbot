"""Verify local immutable snapshots, native scores and recorded policy decisions."""
from pathlib import Path
import json, zipfile, re, tempfile, subprocess
from model import HERE, OUT, Net, sha
import bot_versions
import credit
from train import load

def check(reference):
    parent=OUT.parent
    package=(parent/'t3-bot.wzversion').read_bytes()
    name,js,ai,policy,mod=bot_versions.unpack(package)
    assert name['name']==json.loads(ai)['AI']['name']=='t3-bot'
    assert mod==(parent/'t3-bot.wz').read_bytes()
    teacher=bot_versions.STORE/'e6335d8ae6864fc5a63feca0eb6f6e48'
    assert js==(teacher/'rbot3.js').read_bytes() and policy==(teacher/'policy.zip').read_bytes()
    with tempfile.TemporaryDirectory() as temp:
        assert bot_versions.install(package,Path(temp))==name
    opponent=Path('C:/llama/install/wz/fixture/multiplay/skirmish')
    assert json.loads((parent/'opponent-checksums.json').read_text())=={
        str(p.relative_to(opponent)):sha(p) for p in opponent.rglob('*') if p.is_file()}
    job=Path((parent/'baseline-job.txt').read_text())
    assert mod==(job/'bot.wz').read_bytes()
    baseline=credit.native_score(job,json.loads((parent/'baseline-result.json').read_text()))
    agent=(HERE/'agent.js').read_text()
    heads=Net.load(OUT/'round2').spec['heads']
    with zipfile.ZipFile(reference) as z:
        prefix=z.namelist()[0].split('/')[0]+'/'
        cpp=z.read(prefix+'src/wzapi.cpp').decode()
        funcs=set(re.findall(r'\b(?:isStructureAvailable|componentAvailable|orderDroid\w*|enum\w+|droidCanReach|pursueResearch|buildDroid|makeTemplate|pickStructLocation|getDroid\w+|structureIdle|playerPower|queuedPower|dump)\(',agent))
        assert all('wzapi::'+fn in cpp for fn in funcs)
        for kind,head in [('body','body'),('propulsion','drive'),('structure','build'),('research','lab'),('weapons','tank'),('weapons','borg')]:
            valid=set(json.loads(z.read(prefix+'data/mp/stats/'+kind+'.json')))
            assert set(heads[head])-{'wait','assist','repair','Spade1Mk1'}<=valid
        assert 'Spade1Mk1' in json.loads(z.read(prefix+'data/mp/stats/construction.json'))
        summary=dict(baseline=baseline,master=z.comment.decode(),api_names=sorted(funcs),runs={})
    seen=set()
    for version in ['seed','contact_checked','round2']:
        path=OUT/version
        model=Net.load(path)
        with zipfile.ZipFile(path/'t3-learn.wz') as z:
            code=z.read('multiplay/skirmish/rbot3.js').decode().replace('\r\n','\n')
            weights,source=code.split('\n',1)
            assert json.loads(weights.removeprefix('const T3=').removesuffix(';'))==json.loads((path/'model.json').read_text())
            assert source==(HERE/('seed.js' if version=='seed' else 'agent.js')).read_text()
        games,rows=load(path,model)
        assert len(rows)==(2 if version=='round2' else 4)
        for row in rows:
            assert row['job'] not in seen
            seen.add(row['job'])
        (path/'verified.json').write_text(json.dumps(rows,indent=2))
        summary['runs'][version]=dict(games=len(rows),wins=sum(r['outcome']==1 for r in rows),
            losses=sum(r['outcome']==-1 for r in rows),kills=sum(r['score']['kills'] for r in rows),
            lost=sum(r['score']['droidsLost'] for r in rows),maximum_logp_error=max(r['max_logp_error'] for r in rows))
        del games
    subprocess.run(['node',str(HERE/'test_agent.cjs'),str(OUT/'round2/model.json')],check=True)
    (parent/'verification.json').write_text(json.dumps(summary,indent=2))
    print(summary['runs'])

if __name__=='__main__':
    import sys
    check(Path(sys.argv[1]))
