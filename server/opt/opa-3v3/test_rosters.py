import host, tempfile, unittest
from unittest.mock import MagicMock, patch

class Names(unittest.TestCase):
    def test_retention(self):
        with tempfile.TemporaryDirectory() as root, patch.object(host,'ROOT',host.Path(root)):
            p=host.Pool()
            for i in range(75):
                r=host.Room(2181,MagicMock())
                p.rooms[2181]=r
                p.handle(r.proc,'WZEVENT: lobbyid: test-%d'%i)
                def status(state):
                    s=dict(data=dict(state=state),players=[dict(type='player',name='名'*40)]*6,
                           specs=[dict(type='spec',name='spectator')])
                    p.handle(r.proc,'__WZROOMSTATUS__'+host.json.dumps(s)+'__ENDWZROOMSTATUS__')
                status('lobby')
                self.assertEqual(p.dashboard()['history'][0]['names'],[])
                status('started')
                self.assertEqual(p.dashboard()['history'][0]['names'],['名'*21]*6)
                p.handle(r.proc,None)
            self.assertEqual(p.history.db.execute('SELECT COUNT(*) FROM rosters').fetchone()[0],75)
            self.assertEqual(len(p.dashboard(5)['history'][0]['names']),6)
            self.assertEqual(p.dashboard()['played'],75)
            p.history.db.close()

    def test_prune(self):
        with tempfile.TemporaryDirectory() as root:
            slot=host.Path(root)
            logs=slot/'logs'
            logs.mkdir()
            for name in ['WZlog-1219_102030.txt','netplay-20261219_102030.log','stats-20261219.json','stats.db','lobby.sqlite3','other.txt']:
                f=logs/name
                f.touch()
                host.os.utime(f,(1,1))
            (logs/'init.13.log').touch()
            host.prune(slot)
            self.assertEqual(sorted(x.name for x in logs.iterdir()),['init.13.log','lobby.sqlite3','other.txt','stats.db'])
