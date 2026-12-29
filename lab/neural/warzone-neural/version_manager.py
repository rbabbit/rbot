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


def create(name, policy='economy', *, collect=False, source=None, lineage=None):
    from stable_baselines3 import PPO
    if policy not in ('economy', 'management', 'navigation', 'cannon', 'external', 'combined'):
        raise ValueError('Unknown policy')
    if policy == 'combined':
        import train_combined as trainer
    elif policy == 'external':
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
        if collect and policy not in ('external','combined'):raise ValueError('Only Combined and External PPO supports multiplayer learning')
        checkpoint.write_bytes((source or trainer.CHECKPOINT).read_bytes())
        model = PPO.load(checkpoint, device='cpu')
        if model.num_timesteps <= 0:
            raise ValueError('Train this policy before creating a version')
        options={'collect':True} if collect else {}
        if policy=='combined' and (lineage or {}).get('hold_push'):
            options['hold_push']=True
        trainer.make_controller(model, tmp / 'source.wz', **options)
        out = io.BytesIO()
        with zipfile.ZipFile(tmp / 'source.wz') as src, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as dst:
            dst.writestr('multiplay/skirmish/rbot3.js', src.read('multiplay/skirmish/LeftSweepReserve.js'))
            dst.writestr('multiplay/skirmish/rbot3.json', json.dumps({'AI': {'name': 'RBot', 'js': 'rbot3.js'}}))
        data = versions.package(name, out.getvalue(), checkpoint.read_bytes(), model.num_timesteps, policy)
        manifest = versions.install(data, STORE)
        (STORE / manifest['id'] / 'package.wzversion').write_bytes(data)
        if collect:
            (STORE / manifest['id'] / 'multiplayer.json').write_text(json.dumps(lineage or {'source':policy}))
    return 'Created ' + manifest['name']


def upload(version, destination):
    if not versions.exists(version, STORE) or not version:
        raise ValueError('Unknown local version')
    if not isinstance(destination, str) or not re.fullmatch(r'(?:[A-Za-z0-9][A-Za-z0-9_.-]*@)?[A-Za-z0-9][A-Za-z0-9_.-]*', destination):
        raise ValueError('Enter an SSH destination such as user@wz2100.uk')
    if destination not in ('wz2100.uk','root@wz2100.uk','wz2100.uk','root@wz2100.uk'):
        raise ValueError('Choose the configured VPS at wz2100.uk')
    import multiplayer
    package = STORE / version / 'package.wzversion'
    manifest=versions.unpack(package.read_bytes())[0]
    if manifest['id']!=version:raise ValueError('Wrong version package')
    remote = 'wz-bot-' + uuid.uuid4().hex + '.wzversion'
    # Copy just the package, then use the existing VPS importer.
    multiplayer.transfer(package,remote)
    result=multiplayer.ssh('/usr/bin/python3 /opt/opa-3v3/bot_versions.py import '+remote+' && rm -f -- '+remote)
    destination=multiplayer.SERVER
    imported = json.loads(result.stdout)
    if imported.get('id') != version:
        raise RuntimeError('VPS did not confirm the expected version')
    receipt = STORE / version / 'uploads.json'
    destinations = json.loads(receipt.read_text()) if receipt.exists() else []
    if destination not in destinations:
        destinations.append(destination)
        receipt.write_text(json.dumps(destinations))
    return 'Uploaded '+manifest['name']+' to the VPS lobby. Hosting unchanged.'


def evaluate(key):
    from concurrent.futures import ThreadPoolExecutor
    import arena
    entry=next(v for v in versions.catalog(STORE) if v['id']==key)
    if entry['mode']!='combined':raise ValueError('Choose a combined recording bot')
    parent=json.loads((STORE/key/'multiplayer.json').read_text()).get('parent')
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda rival:arena.evaluate(entry,rival),['BFC','Parent' if parent else 'GateHold']))
    return 'Tests recorded for '+entry['name']+'. See Saved bot tests on Overview.'

def start(operation, *args):
    global task
    with lock:
        if task['state'] == 'running':
            raise ValueError('A version operation is already running')
        task = dict(state='running', message=operation.capitalize() + ' in progress')
    def work():
        global task
        try:
            import multiplayer
            message = {'create': create, 'upload': upload, 'sync': multiplayer.sync,
                       'learn':multiplayer.learn, 'test':evaluate, 'cycle':multiplayer.cycle, 'recording':multiplayer.recording}[operation](*args)
            if operation=='upload':
                try: multiplayer.sync()
                except Exception as exc:message+=' Refresh failed: '+str(exc)
            result = dict(state='success', message=message)
        except Exception as exc:
            result = dict(state='error', message=str(exc))
        with lock:
            task = result
    threading.Thread(target=work, daemon=True).start()
