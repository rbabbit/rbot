"""Local training dashboard. Changes apply when the dashboard is restarted."""
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import lab_status
import lab_options
import version_manager

ROOT = Path(__file__).resolve().parent
lock = threading.Lock()
process = None
active_mode = 'external'
active_limit = 0
active_settings = lab_options.DEFAULTS.copy()


def legacy_training_running():
    for port in (11624,11623):
        try:
            with urllib.request.urlopen(f'http://127.0.0.1:{port}/status', timeout=2) as response:
                if json.load(response).get('running'): return True
        except (OSError, ValueError, urllib.error.URLError):
            continue
    return False


class Handler(BaseHTTPRequestHandler):
    def respond(self, data, mime='application/json', code=200):
        body = data.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        port = self.server.server_port
        return self.headers.get('Host') in (f'127.0.0.1:{port}', f'localhost:{port}')

    def do_GET(self):
        if not self.allowed():
            return self.respond('{}', code=403)
        if self.path == '/':
            return self.respond((ROOT / 'lab.html').read_text(encoding='utf-8'), 'text/html; charset=utf-8')
        if self.path == '/status':
            running = process is not None and process.poll() is None
            rows = lab_status.history()
            return self.respond(json.dumps(dict(running=running, mode=active_mode, limit=active_limit,
                stopping=running and (ROOT / 'stop').exists(), settings=active_settings, history=rows,
                apiVersion=4, exitCode=process.poll() if process else None,
                bench=[json.loads(line) for line in lab_status.tail(ROOT/'external_bench.jsonl').splitlines()
                       if line.startswith('{') and line.endswith('}')], versions=version_manager.status(),
                policyReady={m: (ROOT / (m + '_policy.zip')).is_file() and
                    (ROOT / (m + '_results.jsonl')).is_file() and
                    (ROOT / (m + '_results.jsonl')).stat().st_size > 0 for m in ('economy', 'management', 'navigation', 'cannon', 'external')},
                live=lab_status.live(active_mode, running), log=lab_status.tail(ROOT / (active_mode + '.log'), 16000))))
        if self.path.startswith('/proof/'):
            key=self.path.removeprefix('/proof/')
            row=next((r for r in lab_status.history() if r['job']==key and r.get('proof')),None)
            if row: return self.respond(json.dumps(row['proof'],indent=2))
        if self.path.startswith('/replay/'):
            name = self.path.removeprefix('/replay/')
            row = next((r for r in lab_status.history() if r['job'] == name and r.get('replay')), None)
            if row:
                path = lab_status.safe_job(str(lab_status.RUNS / name))
                if path and (path / 'match.wzrp').is_file():
                    with (path / 'match.wzrp').open('rb') as f:
                        self.send_response(200)
                        self.send_header('Content-Type', 'application/octet-stream')
                        self.send_header('Content-Disposition', 'attachment; filename="' + name + '.wzrp"')
                        self.send_header('Content-Length', str((path / 'match.wzrp').stat().st_size))
                        self.end_headers()
                        shutil.copyfileobj(f, self.wfile)
                    return
        return self.respond('{}', code=404)

    def do_POST(self):
        global process, active_mode, active_limit, active_settings
        port = self.server.server_port
        if not self.allowed() or self.headers.get('X-Lab') != '1' or self.headers.get('Origin') not in (
                f'http://127.0.0.1:{port}', f'http://localhost:{port}'):
            return self.respond('{}', code=403)
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if size < 0 or size > 1024:
                raise ValueError()
            body = json.loads(self.rfile.read(size)) if size else {}
            limit = body.get('limit', 0)
            settings = lab_options.validate(body.get('settings', {}))
            if type(limit) is not int or limit not in (0, 1, 5, 10):
                raise ValueError()
        except (ValueError, AttributeError):
            return self.respond('{}', code=400)
        if self.path in ('/versions/create', '/versions/upload'):
            try:
                if self.path == '/versions/create':
                    version_manager.versions.check_name(body.get('name'))
                    version_manager.start('create', body['name'], body.get('policy', 'economy'))
                else:
                    version_manager.start('upload', body.get('id'), body.get('destination'))
            except (ValueError, KeyError):
                return self.respond('{}', code=400)
            return self.respond('{"ok":true}')
        with lock:
            if self.path in ('/start', '/start/research', '/start/economy', '/start/management', '/start/navigation', '/start/cannon', '/start/external'):
                if (process is not None and process.poll() is None) or legacy_training_running():
                    return self.respond('{}', code=409)
                active_mode = self.path.rsplit('/', 1)[-1] if self.path != '/start' else 'research'
                active_limit = limit
                active_settings = settings
                checkpoint = ROOT / (active_mode + '_policy.zip')
                if checkpoint.exists():
                    backups = ROOT / 'backups'
                    backups.mkdir(exist_ok=True)
                    shutil.copy2(checkpoint, backups / f'{active_mode}-{time.time_ns()}.zip')
                (ROOT / 'stop').unlink(missing_ok=True)
                with (ROOT / (active_mode + '.log')).open('w', encoding='utf-8') as log:
                    process = subprocess.Popen([str(ROOT / '.venv/Scripts/python.exe'), '-u',
                        str(ROOT / 'worker.py'), active_mode, str(limit)], cwd=ROOT,
                        stdout=log, stderr=subprocess.STDOUT,
                        env={**os.environ, 'WZ_LAB_SETTINGS': json.dumps(settings)})
            elif self.path == '/stop' and process is not None and process.poll() is None:
                (ROOT / 'stop').touch()
            elif self.path == '/stop':
                pass
            else:
                return self.respond('{}', code=404)
        return self.respond('{"ok":true}')


if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1]) if len(sys.argv) > 1 else 11625), Handler).serve_forever()
