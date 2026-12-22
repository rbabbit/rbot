"""Offline smoke test with path relocation in a disposable staging tree."""
from restore import stage
from pathlib import Path
import os,sys,tempfile,subprocess
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)/'stage'
    stage(root)
    app=root/'opt/opa-3v3'
    for p in app.rglob('*.py'):
        b=p.read_bytes()
        for prefix in (b'/opt/',b'/var/lib/',b'/run/opa-3v3/'):
            b=b.replace(prefix,bytes(root)+prefix)
        p.write_bytes(b)
    sys.path[:0]=[str(app/'auto'),str(app)]
    import host, motion, rbarchive, public_matches, five_policy
    from hosting_off import disable
    host.ROOT.mkdir(parents=True,exist_ok=True)
    disable(app,host.ROOT)
    host.prepare()
    assert host.History(host.ROOT).recover()==('rbot',0)
    assert rbarchive.qualifies(600) and not rbarchive.qualifies(599)
    assert not public_matches.listed(['RBot','rbabbit'],1,'Finished')
    assert public_matches.listed(['RBot','Test'],2,'Finished')
    bits=motion.state(five_policy.STYLE)['champ']
    assert len(motion.code(five_policy.STYLE,bits))==len(five_policy.SOURCE)
    print('Profiles, maps, visibility, duration and restored champion OK',flush=True)
    motion.path(five_policy.STYLE).unlink()
    subprocess.run([sys.executable,'-B',str(app/'counter-e592af/validate.py')],check=True)
    env=dict(os.environ,HOME=folder,LD_LIBRARY_PATH=f"{root}/opt/rbot-player47/lib:{app}/lib")
    for program in ['wz','counter-e592af/engine','auto/capture6','movement-0814bb73/engine','movement-0814bb73/original-engine']:
        if program=='wz':
            libraries=str(app/'lib')
        else:
            libraries=env['LD_LIBRARY_PATH']
        result=subprocess.run([str(app/program),'--version'],env=dict(env,LD_LIBRARY_PATH=libraries),timeout=10,capture_output=True)
        print(program,result.returncode,(result.stdout+result.stderr)[:160],flush=True)
        result.check_returncode()
