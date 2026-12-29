import json,sys,tempfile,shutil,sqlite3
from pathlib import Path
from unittest.mock import patch
import mp_collector as mc
import multiplayer as m
import version_manager as vm

def run(job,name):
    entry=next(v for v in vm.versions.catalog(vm.STORE) if v['name']==name)
    key=entry['id']
    src=vm.STORE/key
    log=job/'rbot3.0.log'
    raw=[json.loads(x[6:]) for x in log.read_text().splitlines() if x.startswith('WZMP1@')]
    assert len(raw)==sum(line.startswith('LAB_ACK@') for line in (job/'engine.log').read_text(errors='replace').splitlines())
    assert (job/'bot.wz').read_bytes()==(src/'bot.wz').read_bytes()
    outcome=json.loads((job/'outcome.json').read_text())['players'][0]['usertype']
    start=raw[0]['at']//1000
    end=raw[-1]['at']//1000+1
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        store=base/'bot-versions'
        shutil.copytree(src,store/key)
        logs=base/'2181'/'versions'/key/'logs'
        logs.mkdir(parents=True)
        shutil.copyfile(log,logs/log.name)
        (base/'status.json').write_text('{"rooms":{}}')
        d=sqlite3.connect(base/'lobby.sqlite3')
        d.executescript('create table games(id,hosted,played,closed,result,port,map);create table settings(enabled);insert into settings values(0);create table rosters(game,winners);create table bot_versions(game,version);')
        d.execute('insert into games values(1,?,?,?,?,2181,"rbot")',(start-10,start,end,'Finished'))
        d.execute('insert into rosters values(1,?)',(2 if outcome=='loser' else 1,))
        d.execute('insert into bot_versions values(1,?)',(key,))
        d.commit()
        with patch.object(vm,'STORE',store),patch.object(m,'CACHE',base/'cache'),patch.object(m,'fetch',mc.collect),patch.multiple(mc,APP=base,STATE=base,PROFILES=base):
            print(m.sync(),m.sync())
            assert len(m.state()['games'])==1
            print(m.learn(key,'FixtureChild'))
            assert m.state()['games'][0]['used']
            result=next(x for x in m.recordings().values() if 'parent' in x)
            print(result)
            assert result['decisions']==len(raw)
            assert result['before']!=result['after']
            try:m.learn(key,'Repeated')
            except ValueError as exc:assert 'No unused games' in str(exc)
            else:raise AssertionError('duplicate trained')
            d.close()
if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2])
