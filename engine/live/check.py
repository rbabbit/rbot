"""Isolated checks of persistence, concurrency, numeric data and filtering."""
from pathlib import Path
import math, copy, json, sys, tempfile, threading, concurrent.futures
from unittest.mock import patch
if __name__!='__main__': raise SystemExit
sys.path.insert(0,sys.argv[1])
import live5 as l

def report(t=100,won=True):
    return dict(game=dict(mapName=l.GAME_MAP,mapHash=l.MAP_HASH,startDate=t,
        maxPlayers=2,timeout=False,cheated=False,multiTechLevel=1,baseType=2,powerType=2,
        mods='',scavengers=0,alliancesType=0),endDate=t+600000,gameTime=600000,
        playerData=[dict(name='RBot',index=0,usertype='winner' if won else 'loser',
                         kills=50,droidsLost=50,structureKills=1,structuresLost=1),
                    dict(name='Peer',index=1,usertype='loser' if won else 'winner')])

def trial(joined=False,used=True):
    a=l.Session(joined)
    a.feed(a.prefix+'START@[0,37,150,16]')
    x=[.125]*len(l.E['w'][0])
    h=l.encode(l.E,x)
    v=[l.dot(r,h) for r in a.w['trucks']]
    p=[math.exp(y-max(v)) for y in v]
    p=[y/sum(p) for y in p]
    u=(a.rng[1]*16807%2147483647)/2147483647
    action=int(u>=p[0])+int(u>=p[0]+p[1])
    a.feed(a.prefix+'T5P@'+json.dumps([95000,1,'trucks',action,x,p,u]))
    if used:a.feed(a.prefix+'T5U@[95001,1,"trucks"]')
    assert not a.invalid
    return a,action

with tempfile.TemporaryDirectory() as path,patch.object(l,'ROOT',Path(path)):
    assert l.summary()==dict(ready=True,updates=0,games=0,wins=0)
    for joined in (False, True):
        for elapsed in (0,599999,-1,None,'600000'):
            short=report()
            short['gameTime']=elapsed
            assert not trial(joined)[0].finish(short)
            assert not any(Path(path).iterdir())
    assert l.KEYS[-2:]==['scout','support'] and len(l.E['w'][0])==42 and len(l.T['w'][0])==34
    assert len(json.loads(l.Session().payload))==28
    a,act=trial()
    for flag in ('timeout','cheated','mods','mapHash','multiTechLevel','baseType'):
        bad=report()
        bad['game'][flag]=True if flag not in ('baseType','multiTechLevel') else 7
        assert not a.finish(bad)
    bad=report()
    bad['playerData'][1]['ai']={'scriptName':'test.js'}
    assert not a.finish(bad) and not any(Path(path).iterdir())
    assert a.finish(report())
    b,other=trial()
    assert b.w['trucks'][act][0]>a.w['trucks'][act][0]
    assert b.w['research']==a.w['research']
    assert json.loads(b.payload)[15][act]==b.w['trucks'][act][0]
    assert not b.finish(report()) and not a.finish(report())
    no,_=trial(False,False)
    assert not no.finish(report(101)) and l.summary()['updates']==1
    joined,other=trial(True)
    joined.feed('RBEND '+l.PREFIX+l.compact(report(102,False))+l.END+'\n')
    assert l.read()['weights']['trucks'][other][0]<joined.w['trucks'][other][0]
    assert l.summary()==dict(ready=True,updates=2,games=3,wins=2)
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        x,y=trial()[0],trial()[0]
        assert all(pool.map(lambda pair:pair[0].finish(pair[1]),[(x,report(103)),(y,report(104))]))
    assert l.summary()['updates']==4
    for t in range(130):
        trial()[0].finish(report(1000+t))
    assert l.summary()['updates']==134 and len(l.read()['seen'])==128
    files=list(Path(path).iterdir())
    assert {f.name for f in files}=={'live6.json','live6.prev'} and all(f.stat().st_size<=l.LIMIT for f in files)
    print('Win, loss, reject, duplicate, concurrent, rolling checkpoint checks',l.summary(),sum(f.stat().st_size for f in files))
    orig=l.read()
    with patch.object(l.shutil,'disk_usage',return_value=type('Full',(),{'free':0})):
        try:l.write(l.initial())
        except OSError:pass
        else:raise AssertionError
    assert l.read()==orig
    if len(sys.argv)>2:
        l.write(l.initial())
        s=l.Session()
        s.rng=[1253732383,829245075]
        s.prefix='LIVE5/827152704/'
        for line in Path(sys.argv[2]).read_text(encoding='utf8',errors='replace').splitlines():
            s.feed(line)
        assert s.slot==0 and not s.invalid and s.n['timing0'] and s.n['trucks']
        assert s.finish(report()) and l.Session().w!=s.w
        print('Native choices, simulated result in isolated directory',dict(s.n))
