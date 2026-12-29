"""Create immutable lab snapshots and transfer them to the lobby release."""
import io
import json
import re
import subprocess
import tempfile
import threading
import uuid
import zipfile
from pathlib import Path

import bot_versions as versions

ROOT = Path(__file__).resolve().parent
STORE = ROOT / 'bot-versions'
lock = threading.Lock()
task = dict(state='idle', message='')


def status():
    with lock:
        rows = versions.catalog(STORE)
        for row in rows:
            receipt = STORE / row['id'] / 'uploads.json'
            row['uploaded_to'] = json.loads(receipt.read_text()) if receipt.exists() else []
        return dict(task=task.copy(), versions=rows)


def create(name, policy='economy'):
    from stable_baselines3 import PPO
    if policy not in ('economy', 'management', 'navigation', 'cannon', 'external'):
        raise ValueError('Unknown policy')
    if policy == 'external':
        import train_external as trainer
    elif policy == 'cannon':
        import train_cannon as trainer
    elif policy == 'navigation':
        import train_navigation as trainer
    elif policy == 'management':
        import train_management as trainer
    else:
        import train_economy as trainer
    versions.check_name(name)
    if any(r['name'].casefold() == name.casefold() for r in versions.catalog(STORE)):
        raise ValueError('A version with that name already exists')
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        checkpoint = tmp / 'policy.zip'
        checkpoint.write_bytes(trainer.CHECKPOINT.read_bytes())
        model = PPO.load(checkpoint, device='cpu')
        if model.num_timesteps <= 0:
            raise ValueError('Train this policy before creating a version')
        trainer.make_controller(model, tmp / 'source.wz')
        out = io.BytesIO()
        with zipfile.ZipFile(tmp / 'source.wz') as src, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as dst:
            dst.writestr('multiplay/skirmish/rbot3.js', src.read('multiplay/skirmish/LeftSweepReserve.js'))
            dst.writestr('multiplay/skirmish/rbot3.json', json.dumps({'AI': {'name': 'RBot', 'js': 'rbot3.js'}}))
        data = versions.package(name, out.getvalue(), checkpoint.read_bytes(), model.num_timesteps, policy)
        manifest = versions.install(data, STORE)
        (STORE / manifest['id'] / 'package.wzversion').write_bytes(data)
    return 'Created ' + manifest['name']


def upload(version, destination):
    if not versions.exists(version, STORE) or not version:
        raise ValueError('Unknown local version')
    if not isinstance(destination, str) or not re.fullmatch(r'(?:[A-Za-z0-9][A-Za-z0-9_.-]*@)?[A-Za-z0-9][A-Za-z0-9_.-]*', destination):
        raise ValueError('Enter an SSH destination such as user@wz2100.uk')
    package = STORE / version / 'package.wzversion'
    remote = 'wz-bot-' + uuid.uuid4().hex + '.wzversion'
    for cmd in (['scp', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10', package.name, destination + ':' + remote],
                ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10', destination,
                 '/usr/bin/python3', '/opt/opa-3v3/bot_versions.py', 'import', remote]):
        result = subprocess.run(cmd, cwd=package.parent, capture_output=True, text=True, timeout=90)
        if result.returncode:
            raise RuntimeError('Upload or VPS import failed. Check the SSH destination and install the lobby version release. '
                               + result.stderr.strip()[-300:])
    imported = json.loads(result.stdout)
    if imported.get('id') != version:
        raise RuntimeError('VPS did not confirm the expected version')
    receipt = STORE / version / 'uploads.json'
    destinations = json.loads(receipt.read_text()) if receipt.exists() else []
    if destination not in destinations:
        destinations.append(destination)
        receipt.write_text(json.dumps(destinations))
    return 'Uploaded and imported on VPS'


def start(operation, *args):
    global task
    with lock:
        if task['state'] == 'running':
            raise ValueError('A version operation is already running')
        task = dict(state='running', message=operation.capitalize() + ' in progress')
    def work():
        global task
        try:
            message = {'create': create, 'upload': upload}[operation](*args)
            result = dict(state='success', message=message)
        except Exception as exc:
            result = dict(state='error', message=str(exc))
        with lock:
            task = result
    threading.Thread(target=work, daemon=True).start()
