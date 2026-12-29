import version_manager as vm
import train_external as t
from pathlib import Path
import shutil, uuid, sys
if __name__=='__main__':
    label=sys.argv[1]
    found=[r for r in vm.versions.catalog(vm.STORE) if r['name']==label]
    if not found:
        vm.create(label,sys.argv[2] if len(sys.argv)>2 else 'external',collect=True)
    r=next(r for r in vm.versions.catalog(vm.STORE) if r['name']==label)
    folder=vm.STORE/r['id']
    assert (folder/'multiplayer.json').exists()
    job=t.RUNS/('external-'+uuid.uuid4().hex)
    job.mkdir()
    shutil.copyfile(folder/'bot.wz',job/'bot.wz')
    print(job, r,flush=True)
    print(t.run(job))
    print((job/'rbot3.0.log').read_text()[:170])
