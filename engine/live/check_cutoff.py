"""Exercise private totals, native report handling, profile cleanup and public output in isolation."""
import datetime, json, sys, tempfile, zipfile
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace
app=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(app/'auto'),str(app)]
import host, rbarchive as a
from history import History

def recording(t):
    header=a.encode({'gameOptions':{'game':{'map':'RO_1v1Full_FIX'},'netplay.players':[{},dict(name='Peer')]}})
    footer=a.encode(dict(gameTimeElapsed=t))
    length=len(footer).to_bytes(4,'big')
    return b'WZrp'+len(header).to_bytes(4,'big')+header+b'\0'*16+length+footer+length

def report(t):
    game=dict(mapName='RO_1v1Full_FIX',timeout=False,cheated=False)
    players=[dict(name='RBot',index=0,position=0,kills=3,usertype='winner'),
             dict(name='Peer',index=1,position=1,kills=2,usertype='loser')]
    return dict(gameTime=t,endDate=1,game=game,playerData=players)

with tempfile.TemporaryDirectory() as td, patch.object(Path,'is_mount',return_value=True):
    root=Path(td);a.ROOT=root/'archive';a.HOME=root/'data';a.LAB=root/'profiles';a.PUBLIC=a.ROOT/'public'
    a.PUBLIC.mkdir(parents=True);a.HOME.mkdir()
    (a.PUBLIC/'tech.json').write_text('{}')
    hist=History(a.HOME,rbot_eligible=a.rated)
    pool=SimpleNamespace(history=hist)
    paths={}
    for i,t in enumerate([599999,600000,606002,322802,599900,599000,46000],1):
        proc=SimpleNamespace(loaded=True,learner=Mock())
        r=host.Room(2181,proc,'rbot')
        r.lobby=str(i);r.phase='playing';r.started=1730000000+i*3600
        folder=a.LAB/'2181'
        if i in (1,2,5,6,7):folder=folder/'versions'/('e'*32)
        folder=folder/'replay/multiplay';folder.mkdir(exist_ok=True,parents=True)
        name=datetime.datetime.fromtimestamp(r.started,datetime.timezone.utc).strftime('%Y%m%d_%H%M%S')
        paths[i]=folder/(name+'_multiplay_p13.wzrp')
        paths[i].write_bytes(recording(t))
        if i<=3:
            host.Pool.report(pool,r,'__REPORTextended__'+json.dumps(report(t))+'__ENDREPORTextended__')
            assert proc.learner.finish.call_count==int(t>=600000)
            assert bool(r.reason)==(i==1)
        else:
            r.names=['RBot','Peer']
            hist.record(r)
            if i==4:r.reason='Exited'
            if i==5:
                r.finished=1
                hist.result(r,r.names,1)
            if i==6:continue  # Open match, never delete
            if i==7:
                r.reason='Exited'
                paths[i].write_bytes(b'WZrp') # Incomplete, never delete
        hist.close(r)
    assert not (a.PUBLIC/'1.json.gz').exists()
    for _ in range(2):a.maintain()
    assert not any(paths[i].exists() for i in (1,4,5))
    assert paths[6].exists() and paths[7].exists()
    for i,t in [(2,600000),(3,606002)]:
        with zipfile.ZipFile(a.PUBLIC/f'{i}.zip') as f:
            assert f.read(paths[i].name)==recording(t)
    assert set(p.name for p in (a.ROOT/'listed').iterdir())=={'2','3'}
    assert {r['duration'] for r in json.loads((a.PUBLIC/'listed.json').read_bytes()).values()}=={600,606}
    matches=json.loads((a.PUBLIC/'results.json').read_bytes())
    assert hist.public_results()==matches and len(matches)==2
    assert hist.page(0)['rbot']==dict(wins=2,losses=0)
    assert not a.qualifies_ms(None) and not a.short_ms(-1)
    assert not a.short_ms(False) and not a.short_ms(600000)
    hist.db.close()
    print('Passed: 599.999s dropped, 600s and 606.002s retained, learner gate, profile cleanup, active file, private totals, public feed and download markers.')
