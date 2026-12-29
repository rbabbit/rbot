import json
import shutil
import subprocess
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import dashboard
import lab_options
import lab_status


class DashboardTests(unittest.TestCase):
    def test_options(self):
        self.assertEqual(lab_options.validate({'n_epochs': 4})['n_epochs'], 4)
        for value in ({'n_epochs': 100}, {'learning_rate': True}, {'unexpected': 1}):
            with self.assertRaises(ValueError):
                lab_options.validate(value)

    def test_history_and_live(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runs = root / 'runs'
            job = runs / ('economy-' + 'a' * 32)
            job.mkdir(parents=True)
            (job / 'engine.log').write_text('Game State [gameTime: 123000]\n'
                'ECON_STEP@{"obs":[0.5,1,0],"action":1}\n'
                '__REPORTextended__{"gameTime":123000,"playerData":[{},{}]}', encoding='utf-8')
            (root / 'economy_results.jsonl').write_text(json.dumps(dict(job=str(job), reward=1,
                decisions=128, weights_changed=True)) + '\n', encoding='utf-8')
            with patch.object(lab_status, 'ROOT', root), patch.object(lab_status, 'RUNS', runs.resolve()):
                self.assertEqual(lab_status.history()[0]['outcome'], 'win')
                self.assertEqual(lab_status.live('economy', True)['last']['action'], 1)
                self.assertIsNone(lab_status.safe_job(str(root)))

    def test_http_status_and_page(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), dashboard.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f'http://127.0.0.1:{server.server_port}'
            with urllib.request.urlopen(base + '/status') as response:
                self.assertIn('history', json.load(response))
            with urllib.request.urlopen(base + '/') as response:
                self.assertIn(b'Match history', response.read())
            request = urllib.request.Request(base + '/start/economy', data=b'{"limit":999}',
                headers={'X-Lab': '1', 'Origin': base, 'Content-Type': 'application/json'})
            with self.assertRaises(urllib.error.HTTPError) as exc:
                urllib.request.urlopen(request)
            self.assertEqual(exc.exception.code, 400)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    @unittest.skipUnless(shutil.which('node'), 'Node required for JavaScript syntax check')
    def test_browser_script_syntax(self):
        html = (Path(__file__).parent / 'lab.html').read_text(encoding='utf-8')
        script = html.split('<script>', 1)[1].split('</script>', 1)[0]
        subprocess.run(['node', '--check'], input=script, text=True, check=True, capture_output=True)


if __name__ == '__main__':
    unittest.main()
