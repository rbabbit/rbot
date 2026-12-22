import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch, MagicMock
import host


class Check(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        host.ROOT = Path(tmp.name)
        old = host.ROOT / '2181'
        old.mkdir()
        (old / 'config').write_text('[General]\nhostAutoNotReadyKickSeconds=0\nhostAutoLagKickSeconds=60\n')
        host.prepare()
        host.prepare()
        for port in host.PORTS:
            lines = (host.ROOT / str(port) / 'config').read_text().splitlines()
            self.assertEqual([s for s in lines if s.startswith('hostAutoLagKickSeconds=')],
                             ['hostAutoLagKickSeconds=120'])
            self.assertEqual([s for s in lines if s.startswith('hostAutoNotReadyKickSeconds=')],
                             ['hostAutoNotReadyKickSeconds=120'])
            cfg = host.json.loads((host.ROOT / str(port) / 'autohost/opa.json').read_text())
            self.assertTrue(cfg['locked']['teams'] and cfg['locked']['alliances'])
            self.assertFalse(cfg['locked']['readybeforefull'])
            self.assertTrue(cfg['locked']['ai'])
            self.assertEqual(cfg['challenge']['maxPlayers'], 6)
            self.assertFalse(cfg['locked']['position'])
            self.assertEqual([(cfg[f'player_{i}']['position'], cfg[f'player_{i}']['team'])
                              for i in range(6)], [(0,0),(1,0),(2,0),(3,1),(4,1),(5,1)])
            self.assertEqual((host.ROOT / str(port) / 'config').read_text().splitlines().count('playerName=rbabbit'), 1)
        if not os.getenv('OPA_NATIVE'):
            factory = patch('host.launch', side_effect=lambda port, q, key: MagicMock(pid=port, returncode=0))
            factory.start()
            self.addCleanup(factory.stop)
        self.pool = host.Pool()
        self.addCleanup(self.pool.history.db.close)
        self.addCleanup(self.stop)
        self.pool.tick()

    def stop(self):
        self.pool.stopping = True
        self.pool.tick()
        if os.getenv('OPA_NATIVE'):
            self.wait(lambda: not self.pool.rooms)

    def wait(self, condition):
        end = time.monotonic() + 25
        while not condition():
            self.assertLess(time.monotonic(), end)
            try:
                proc, line = self.pool.events.get(timeout=0.25)
                # This fixture has no route to the internet. Exercise error handling separately.
                if line and line.startswith(('WZEVENT: lobbyerror','WZEVENT: lobbysocketerror')):
                    continue
                if line and line.startswith('__WZROOMSTATUS__'):
                    status = host.json.loads(line.split('__WZROOMSTATUS__')[1].split('__ENDWZROOMSTATUS__')[0])
                    if status['data']['state'] == 'lobby':
                        self.assertEqual([s['name'] for s in status['specs'] if s.get('host')], ['rbabbit'])
                self.pool.handle(proc, line)
            except host.queue.Empty:
                pass
            self.pool.tick()

    def test_rotation(self):
        p = self.pool
        a = p.rooms[2181]
        if os.getenv('OPA_NATIVE'):
            self.wait(lambda: a.phase == 'waiting' and a.players == 0)
        self.assertEqual(len(p.rooms), 1)
        for _ in range(3):
            p.handle(a.proc, 'WZEVENT: startMultiplayerGame')
            p.tick()
        b = p.rooms[2182]
        if os.getenv('OPA_NATIVE'):
            self.wait(lambda: b.phase == 'waiting' and b.players == 0)
        self.assertIs(p.rooms[2181], a)
        p.handle(b.proc, 'WZEVENT: startMultiplayerGame')
        for _ in range(20):
            p.tick()
        self.assertEqual(list(p.rooms.values()), [a,b])
        a.stop()
        p.tick()
        self.assertEqual(len(p.rooms), 2)
        if os.getenv('OPA_NATIVE'):
            self.wait(lambda: 2181 in p.rooms and p.rooms[2181] is not a and p.rooms[2181].phase == 'waiting')
        else:
            p.handle(a.proc, None)
            p.tick()
        self.assertIsNot(p.rooms[2181], a)
        self.assertIs(p.rooms[2182], b)
        p.handle(a.proc, 'WZEVENT: startMultiplayerGame')
        self.assertNotEqual(p.rooms[2181].phase, 'playing')

    @unittest.skipIf(os.getenv('OPA_NATIVE'), 'controller only')
    def test_welcome(self):
        p = self.pool
        r = p.rooms[2181]
        r.phase = 'waiting'
        r.send = MagicMock()
        a, b = 'a' * 64, 'b' * 64
        def join(identity):
            p.handle(r.proc, f'WZEVENT: player join: 0 key {identity} ip name')
        messages = host.welcome_commands(a).splitlines()
        self.assertEqual(len(messages), 3)
        rows = []
        for message in messages:
            self.assertTrue(message.startswith(f'chat direct {a} '))
            decoded = message.split(' ', 3)[3].replace(r'\n', '\n')
            self.assertLessEqual(len(decoded.encode()), 255)
            rows.extend(decoded.split('\n'))
        self.assertEqual(len(rows), 9)
        self.assertEqual(rows[1], '')
        self.assertEqual(rows[2], '═' * 36)
        self.assertEqual(rows[7], rows[2])
        self.assertIn('Android gameplay stats', rows[6])
        self.assertEqual(rows[-1], 'Available on Google Play  |  https://wz2100.uk')
        join(a)
        r.send.assert_called_once_with(host.welcome_commands(a))
        join(a)
        join(b)
        r.tick(time.monotonic()+20)
        self.assertEqual([c.args[0] for c in r.send.call_args_list if c.args[0].startswith('chat')],
                         [host.welcome_commands(key) for key in (a,b)])
        p.handle(r.proc, f'WZEVENT: playerLeft: 1 1 key {b} ip name reason')
        r.send.reset_mock()
        join(b)
        r.send.assert_called_once_with(host.welcome_commands(b))
        p.handle(r.proc, 'WZEVENT: startMultiplayerGame')
        join('c' * 64)
        self.assertEqual(r.send.call_count, 1)

    @unittest.skipIf(os.getenv('OPA_NATIVE'), 'controller only')
    def test_backoff(self):
        p = self.pool
        a = p.rooms[2181]
        p.handle(a.proc, 'WZEVENT: lobbyerror (RATE_LIMITED): test')
        p.handle(a.proc, None)
        p.tick()
        self.assertFalse(p.rooms)
        retry_pool = host.Pool()
        self.addCleanup(retry_pool.history.db.close)
        self.assertGreater(retry_pool.retry, time.time()+890)

    @unittest.skipIf(os.getenv('OPA_NATIVE'), 'controller only')
    def test_cooldown(self):
        p = self.pool
        with patch('host.time.time',return_value=1000) as now:
            a = p.rooms[2181]
            p.handle(a.proc, 'WZEVENT: lobbyerror (429): test')
            p.handle(a.proc,None)
            self.assertEqual(p.retry,1900)
            p.control('stop','opa')
            p.control('host','rb')
            self.assertFalse(p.rooms)
            q=host.Pool()
            self.addCleanup(q.history.db.close)
            now.return_value=1899
            q.tick()
            self.assertFalse(q.rooms)
            now.return_value=1900
            q.tick()
            self.assertEqual([x.key for x in q.rooms.values()],['rb'])
            q.handle(q.rooms[2181].proc,'WZEVENT: lobbyerror (RATE_LIMITED): test')
            self.assertEqual(q.retry,2800)

    @unittest.skipIf(os.getenv('OPA_NATIVE'), 'controller only')
    def test_crash_and_status(self):
        p = self.pool
        a = p.rooms[2181]
        p.handle(a.proc, '__WZROOMSTATUS__{"data":{"state":"started"}}__ENDWZROOMSTATUS__')
        p.tick()
        b = p.rooms[2182]
        p.handle(b.proc, None)
        p.tick()
        self.assertEqual(list(p.rooms.values()), [a])
        self.assertGreater(p.retry, time.time())


if __name__ == '__main__':
    unittest.main()
