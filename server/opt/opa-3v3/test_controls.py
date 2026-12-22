import host, tempfile, unittest, json
from unittest.mock import patch, MagicMock
from panel_server import Request

class Controls(unittest.TestCase):
    def test_actions(self):
        with tempfile.TemporaryDirectory() as d, patch.object(host,'ROOT',host.Path(d)), patch('host.launch',side_effect=lambda port,q,key:MagicMock(pid=port,returncode=0)):
            p=host.Pool()
            p.tick()
            a=p.rooms[2181]
            p.handle(a.proc,'WZEVENT: lobbyid: one')
            version=p.revision
            p.control('host','rb')
            p.handle(a.proc,None)
            p.tick()
            b=p.rooms[2181]
            assert b.key=='rb'
            for idx in [2181,2182]:
                r=p.rooms[idx]
                for _ in range(2):
                    p.handle(r.proc,'WZEVENT: lobbyid: '+str(idx))
                    p.handle(r.proc,'__WZROOMSTATUS__{"data":{"state":"started"}}__ENDWZROOMSTATUS__')
                    p.tick()
            assert len(p.rooms)==2
            assert (p.dashboard()['hosted'],p.dashboard()['played'])==(3,2)
            req=Request(data=dict(version=version,action='kill',key='rb'))
            req.dispatch(p)
            assert req.reply.get()[0]==409
            p.control('stop','rb')
            assert not any(r.stop_at for r in p.rooms.values())
            p.control('kill','rb')
            for r in list(p.rooms.values()):
                r.proc.kill.assert_called_once()
                p.handle(r.proc,None)
            p.tick()
            assert not p.rooms
            p.history.db.close()
            q=host.Pool()
            assert q.key=='rb' and not q.enabled and q.dashboard()['played']==2
            q.history.db.close()

if __name__=='__main__':
    unittest.main()
