"""Offline preflight using the real terrain, initial objects and frozen network.
The JS bindings are test doubles. This neither starts nor queries an engine match.
"""
from battle import *
from relay import event_complete, new_seed, choose
import struct, tempfile, subprocess, io
from fieldboard import Board

def fixture():
    with zipfile.ZipFile(ar.FIX/'maps/2c-RO_1v1Full_FIX.wz') as z:
        raw=z.read('game.map')
        _,v,w,h=struct.unpack_from('<4sIII',raw)
        assert (v,w,h)==(40,37,150)
        tile=z.read('ttypes.ttp')
        terrain=[struct.unpack_from('<H',tile,12+2*(struct.unpack_from('<H',raw,16+4*i)[0]&511))[0] for i in range(w*h)]
        def items(kind):
            return [dict(x=p['position'][0]//128,y=p['position'][1]//128,id=p['id'],key=p.get('name'))
                    for p in json.loads(z.read(kind+'.json'))[kind+'s'] if p.get('startpos')==0]
        return dict(trucks=items('droid'),buildings=[dict(x=p['position'][0]//128,y=p['position'][1]//128,id=p['id'],key=p['name'])
                     for p in json.loads(z.read('struct.json'))['structures'] if p.get('startpos')==0 and 'Mod' not in p['name']],
                    terrain=terrain)

def check():
    install()
    model=exp.check_source()
    c=catalog(model)
    names=model['brain']['catalog']['families']
    seed=ar.read(base.SEED)
    history=seed['history']
    test=dict(seed=seed,results=[dict(num=i+1,replay=str(i),learned=i%2==1) for i in range(500)])
    assert len(new_seed(test)['seed']['history'])==len(history)+250
    test['results'].pop()
    try:new_seed(test)
    except ValueError:pass
    else:raise AssertionError("premature start")
    evt=dict(phase='Complete',active=[],total=500,results=[{}]*500)
    event_complete(io.BytesIO(b': heartbeat\n\ndata: {"phase":"Running"}\n\ndata: '+json.dumps(evt,separators=(',',':')).encode()+b'\n\n'))
    try:event_complete(io.BytesIO(b'data: {"phase":"Running"}\n'))
    except ConnectionError:pass
    else:raise AssertionError("lost connection")
    pick=rank(c['families'],names,history)
    first=pick['ranked'][0]['plan']
    assert len({v['plan']['layoutId'] for v in pick['ranked'][:8]})==8
    def updated(value):
        extra=dict(history[-1],plan=first,context=pick['context'],reward=value)
        return rank(c['families'],names,history+[extra])
    a,b=updated(.8),updated(-.8)
    assert a['ranked'][0]['plan']['layoutId']!=b['ranked'][0]['plan']['layoutId']
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        original=exp.ROOT
        try:
            exp.ROOT=Path(temp)
            exp.package(model,c,history,'match001',pick,1)
            bot=(exp.ROOT/'match001/rbot3.js').read_text(encoding='utf8')
            board=base.board=Board(exp.ROOT,500,8)
            board.begin(1,first['mix'])
            assert json.loads(board.snapshot())['active'][0]['layout']==first['layoutId']
            assert choose(c['families'],names,history)['ranked'][0]['plan']['layoutId']!=first['layoutId']
            js='const fixture='+json.dumps(fixture())+';\n'+(HERE/'fixture.js').read_text()+bot+'\n'+(HERE/'checks.js').read_text()
            path=exp.ROOT/'test.js'
            path.write_text(js,encoding='utf8')
            subprocess.run(['node',str(path)],check=True)
            path.write_text((HERE/'series.html').read_text(encoding='utf8').split('<script>')[1].split('</script>')[0],encoding='utf8')
            subprocess.run(['node','--check',str(path)],check=True)
        finally:exp.ROOT=original
    print('Offline checks passed. No native matches started or queried.')
if __name__=='__main__':check()
