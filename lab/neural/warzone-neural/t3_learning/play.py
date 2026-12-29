"""Local, isolated 4.7 matches. No changes to the lobby or opponent."""
import sys, uuid, json, shutil, concurrent.futures
from model import OUT, Net, sha
import train_external as base
import credit

def run(version):
    path=OUT/version
    job=base.RUNS/('external-'+uuid.uuid4().hex)
    job.mkdir()
    src=path/'t3-learn.wz'
    shutil.copyfile(src,job/'bot.wz')
    print('Playing',version,job,flush=True)
    result=base.run(job)
    score=credit.native_score(job,result)
    assert (job/'rbot3.0.log').stat().st_size>100
    row=dict(job=str(job),package=sha(src),model=sha(path/'model.json'),seconds=result['seconds'],
             outcome=base.terminal_reward(result),score=score)
    (path/(job.name+'.json')).write_text(json.dumps(row,indent=2))
    print(row,flush=True)

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(run,sys.argv[1:]))
