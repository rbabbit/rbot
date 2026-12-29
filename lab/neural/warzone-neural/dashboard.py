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
import compare
import lab_options
import version_manager
import multiplayer

ROOT = Path(__file__).resolve().parent
lock = threading.Lock()
process = None
active_mode = 'combined'
active_limit = 0
active_opponent='Rotate'
started_at = None
active_settings = lab_options.DEFAULTS.copy()


def legacy_training_running():
    for port in (11630,11629,11628,11627,11626,11625,11624,11623):
        if __name__=='__main__' and port==(int(sys.argv[1]) if len(sys.argv)>1 else 11625):
            continue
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

    def serve_file(self, path, mime, name=None):
        if not path.is_file() or path.is_symlink():
            return self.respond('{}', code=404)
        with path.open('rb') as src:
            self.send_response(200)
            self.send_header('Content-Type', mime)
            if name:
                self.send_header('Content-Disposition', 'attachment; filename="' + name + '"')
            self.send_header('Cache-Control','no-store' if name else 'private, max-age=3600')
            self.send_header('Content-Length', str(os.fstat(src.fileno()).st_size))
            self.end_headers()
            shutil.copyfileobj(src,self.wfile)

    def do_GET(self):
        if not self.allowed():
            return self.respond('{}', code=403)
        if self.path == '/':
            return self.respond((ROOT / 'lab.html').read_text(encoding='utf-8'), 'text/html; charset=utf-8')
        if self.path == '/gatehold.png':
            return self.serve_file(ROOT/'gatehold.png','image/png')
        if self.path.startswith('/snapshot/'):
            key=self.path.removeprefix('/snapshot/')
            entry=next((v for v in version_manager.status()['versions'] if v['id']==key),None)
            if entry and version_manager.versions.ID.fullmatch(key):
                return self.serve_file(version_manager.STORE/key/'package.wzversion',
                    'application/octet-stream',entry['name']+'.wzversion')
        if self.path == '/status':
            running = process is not None and process.poll() is None
            rows = lab_status.history()
            return self.respond(json.dumps(dict(running=running, mode=active_mode, limit=active_limit,
                stopping=running and (ROOT / 'stop').exists(), settings=active_settings, history=rows,
                apiVersion=8,comparison=compare.status(),opponent=active_opponent, exitCode=process.poll() if process else None,
                started=started_at, checkpoints=lab_status.checkpoints(), mp=multiplayer.state(),
                bench=lab_status.benchmarks(), versions=version_manager.status(),
                policyReady={m: (ROOT / (m + '_policy.zip')).is_file() and
                    (ROOT / (m + '_results.jsonl')).is_file() and
                    (ROOT / (m + '_results.jsonl')).stat().st_size > 0 for m in ('economy', 'management', 'navigation', 'cannon', 'external', 'combined')},
                live=lab_status.live(active_mode, running, started_at), log=lab_status.tail(ROOT / (active_mode + '.log'), 16000))))
        if self.path.startswith('/comparison/'):
            report=compare.previous(self.path.split('/')[-1])
            return self.respond(json.dumps(report),code=200 if report else 404)
        if self.path.startswith('/proof/'):
            key=self.path.removeprefix('/proof/')
            row=next((r for r in lab_status.history() if r['job']==key and r.get('proof')),None)
            if row: return self.respond(json.dumps(row['proof'],indent=2))
        if self.path.startswith('/replay/'):
            name = self.path.removeprefix('/replay/')
            if any(r['job']==name and r.get('replay') for r in lab_status.history()+lab_status.benchmarks()) or compare.replay_allowed(name):
                folder=lab_status.safe_job(str(lab_status.RUNS/name))
                if folder:
                    return self.serve_file(folder/'match.wzrp','application/octet-stream',name+'.wzrp')
        return self.respond('{}', code=404)

    def do_POST(self):
        global process, active_mode, active_limit, active_settings, started_at, active_opponent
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
            opponent=body.get('opponent','Rotate')
            if opponent not in ('Rotate','BFC','GateHold','Version4','SelfPlay'):raise ValueError()
            settings = lab_options.validate(body.get('settings', {}))
            if type(limit) is not int or limit not in (0, 1, 5, 10):
                raise ValueError()
        except (ValueError, AttributeError):
            return self.respond('{}', code=400)
        if self.path=='/comparison/stop':
            compare.stop.set()
            return self.respond('{"ok":true}')
        if self.path=='/comparison/start':
            with lock:
                if (process and process.poll() is None) or version_manager.status()['task']['message']=='Test in progress' and version_manager.status()['task']['state']=='running':
                    return self.respond('{}',code=409)
                try:compare.schedule(body.get('id'),body.get('rival'),body.get('rounds'))
                except ValueError:return self.respond('{}',code=400)
                except RuntimeError:return self.respond('{}',code=409)
            return self.respond('{"ok":true}')
        if self.path=='/mp/auto':
            try:
                multiplayer.automate(body.get('batch'))
                return self.respond('{"ok":true}')
            except ValueError:
                return self.respond('{}',code=400)
        if self.path in ('/mp/sync','/mp/recording','/mp/learn','/mp/upload','/mp/test'):
            try:
                op=self.path.split('/')[-1]
                if op=='sync':
                    version_manager.start(op)
                elif op=='recording':
                    version_manager.start(op,version_manager.versions.check_name(body.get('name')),body.get('policy','combined'))
                else:
                    key=body.get('id')
                    if not isinstance(key,str) or key not in multiplayer.recordings():
                        raise ValueError('Select a multiplayer recording version')
                    if op=='test':
                        with lock:
                            if compare.active():return self.respond('{}',code=409)
                            version_manager.start(op,key)
                    elif op=='learn':
                        version_manager.start(op,key,version_manager.versions.check_name(body.get('name')))
                    else:
                        version_manager.start(op,key,multiplayer.SERVER)
            except (ValueError,KeyError):
                return self.respond('{}',code=400)
            return self.respond('{"ok":true}')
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
            if self.path in ('/start', '/start/research', '/start/economy', '/start/management', '/start/navigation', '/start/cannon', '/start/external','/start/combined'):
                if (process is not None and process.poll() is None) or compare.active() or legacy_training_running():
                    return self.respond('{}', code=409)
                active_mode = self.path.rsplit('/', 1)[-1] if self.path != '/start' else 'research'
                active_limit = limit
                active_opponent=opponent if active_mode=='combined' else 'BFC'
                active_settings = settings
                checkpoint = ROOT / (active_mode + '_policy.zip')
                if checkpoint.exists():
                    backups = ROOT / 'backups'
                    backups.mkdir(exist_ok=True)
                    shutil.copy2(checkpoint, backups / f'{active_mode}-{time.time_ns()}.zip')
                (ROOT / 'stop').unlink(missing_ok=True)
                with (ROOT / (active_mode + '.log')).open('w', encoding='utf-8') as log:
                    started_at = time.time()
                    process = subprocess.Popen([str(ROOT / '.venv/Scripts/python.exe'), '-u',
                        str(ROOT / 'worker.py'), active_mode, str(limit)], cwd=ROOT,
                        stdout=log, stderr=subprocess.STDOUT,
                        env={**os.environ, 'WZ_RIVAL':active_opponent, 'WZ_LAB_SETTINGS': json.dumps(settings)})
            elif self.path == '/stop' and process is not None and process.poll() is None:
                (ROOT / 'stop').touch()
            elif self.path == '/stop':
                pass
            else:
                return self.respond('{}', code=404)
        return self.respond('{"ok":true}')


def watch_candidates():
    while True:
        try:
            with lock:
                if (not compare.active() and not (process and process.poll() is None)
                    and version_manager.status()['task']['state']!='running'):
                    key=compare.next_candidate()
                    if key:compare.schedule(key,'All',1,automatic=True)
        except Exception as e:
            print('Benchmark postponed',e,flush=True)
        time.sleep(10)

def watch_vps():
    while True:
        try:
            if multiplayer.state()['auto']['batch']:
                version_manager.start('cycle')
        except (ValueError,OSError) as exc:
            print('Sync postponed',exc,flush=True)
        time.sleep(90)

if __name__ == '__main__':
    server=ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1]) if len(sys.argv) > 1 else 11625), Handler)
    # Retire the old dashboard's polling preference once, leaving the existing host alone.
    old_cfg=multiplayer.CACHE/'training.json'
    if old_cfg.exists() and not (multiplayer.CACHE/'polling.json').exists():
        batch=multiplayer.read(old_cfg)['batch']
        multiplayer.write(old_cfg,{'batch':0})
        multiplayer.automate(batch)
    threading.Thread(target=watch_vps,daemon=True).start()
    threading.Thread(target=watch_candidates,daemon=True).start()
    server.serve_forever()
