import host, tempfile, unittest, json
from unittest.mock import MagicMock, patch
from panel_server import Request

class Rbot(unittest.TestCase):
    def test_duels(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(host,'ROOT',host.Path(tmp)), patch('host.launch',side_effect=lambda port,q,key:MagicMock(pid=port,returncode=0)):
            host.prepare()
            target=host.Path(tmp)/'results.json'
            p=host.Pool(target)
            self.addCleanup(p.history.db.close)
            p.control('stop','opa')
            p.tick()
            assert not p.rooms
            req=Request(data=dict(action='host',key='rbot',version=p.revision))
            req.dispatch(p)
            assert req.reply.get()[0]==200
            for i,mask in enumerate([1,2,0]):
                r=next(r for r in p.rooms.values() if r.phase=='opening')
                assert r.key=='rbot'
                p.handle(r.proc,'WZEVENT: lobbyid: case'+str(i))
                status=dict(data=dict(state='started'),players=[dict(type='bot',name='RBot'),dict(type='player',name='opponent')])
                p.handle(r.proc,'__WZROOMSTATUS__'+json.dumps(status)+'__ENDWZROOMSTATUS__')
                p.tick()
                assert len(p.rooms)==2 and r.players==1 and r.names==['RBot','opponent']
                data=dict(endDate=1,game=dict(mapName='RO_1v1Full_FIX',timeout=not mask),playerData=[
                    dict(index=0,name='Blue-RBot',ai=dict(scriptName='rbot3.js'),usertype='loser' if mask==2 else 'winner'),
                    dict(index=1,name='opponent',usertype='winner' if mask==2 else 'loser')])
                p.handle(r.proc,'__REPORTextended__'+json.dumps(data)+'__ENDREPORTextended__')
                p.handle(r.proc,None)
                assert p.dashboard()['history'][0]['winners']==mask
            public=json.loads(target.read_text())
            assert [x["outcome"] for x in public]==[None,'loss','win']
            assert all(set(x)=={'date','opponent','outcome'} and x['opponent']=='opponent' for x in public)
            assert p.dashboard()['rbot']==dict(wins=1,losses=1)
            assert all(len(line.split(' ',3)[3].encode())<=255 for line in host.welcome_commands('a'*64,'rbot').splitlines())
