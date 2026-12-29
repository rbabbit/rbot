"""Isolated Warzone matches. Immutable inputs, checked scores and separate replays."""
from pathlib import Path
import sys, time, json, concurrent.futures, uuid, shutil, hashlib, threading, statistics, zipfile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import OUT,sha,ROOT
import train_external as base
import credit
HOUR=OUT.parent/'hour'
FIX=Path('C:/llama/install/wz/fixture')
OPP=FIX/'multiplay/skirmish'
def check():
    assert json.loads((OUT.parent/'opponent-checksums.json').read_text())=={str(p.relative_to(OPP)):sha(p) for p in OPP.rglob('*') if p.is_file()}
    assert sha(OUT.parent/'t3-bot.wz')=='96cb5ad812e75672f4a68cc75d85ca79b8c98799a32c5b84bb86e308b8c4a233'
    test=json.loads((FIX/'tests/test.json').read_text())
    assert test['challenge']['map']=='RO_1v1Full_FIX' and test['player_1']['ai'].endswith('/bfc_trainer.js')
def package(version):
    if version=='t3': return OUT.parent/'t3-bot.wz'
    if version=='round2': return OUT/'round2/t3-learn.wz'
    return HOUR/version/'bot.wz'
def read(path):return json.loads(path.read_text())
def rows(label):return [read(p) for p in sorted((HOUR/label).glob('match-*.json'))]
def run(pair):
    label,version=pair
    dest=HOUR/label
    dest.mkdir(exist_ok=True)
    src=package(version)
    job=base.RUNS/('external-'+uuid.uuid4().hex)
    job.mkdir()
    start=time.time()
    shutil.copyfile(src,job/'bot.wz')
    record=dict(job=str(job),version=version,package=sha(src),start=start)
    pending=dest/('running-'+job.name+'.json')
    pending.write_text(json.dumps(record))
    try:
        result=base.run(job)
        score=credit.native_score(job,result)
        assert sha(job/'bot.wz')==record['package'] and (job/'rbot3.0.log').stat().st_size>100
        record.update(seconds=result['seconds'],outcome=base.terminal_reward(result),score=score,
            built=result['players'][0]['droidsBuilt'],wall=round(time.time()-start,2),replay=sha(job/'match.wzrp'))
        pending.write_text(json.dumps(record))
        pending.rename(dest/('match-'+job.name+'.json'))
        print(label,version,result['seconds'],record['outcome'],*score.values(),record['wall'],flush=True)
    except Exception as ex:
        pending.rename(dest/('error-'+job.name+'.json'))
        print('ERROR',job,ex,flush=True)
        raise
def games(pairs):
    check()
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        list(pool.map(run,pairs))
    check()
def summary(label):
    data=rows(label)
    if not data:return {}
    totals={k:sum(d['score'][k] for d in data) for k in data[0]['score']}
    return dict(games=len(data),wins=sum(d['outcome']==1 for d in data),losses=sum(d['outcome']==-1 for d in data),
        seconds=round(statistics.mean(d['seconds'] for d in data)),**totals)
if __name__=='__main__':
    pairs=[]
    for a in sys.argv[1:]:
        label,version,n=a.split('/')
        pairs.extend([(label,version)]*int(n))
    games(pairs)
    for label in sorted(set(p[0] for p in pairs)):print(label,summary(label))
