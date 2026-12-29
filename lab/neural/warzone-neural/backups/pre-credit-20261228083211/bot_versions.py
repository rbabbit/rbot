"""Immutable bot version packages shared by the lab and lobby."""
import hashlib
import io
import json
import re
import sys
import time
import uuid
import zipfile
from pathlib import Path

STORE = Path(__file__).resolve().parent / 'bot-versions'
ID = re.compile(r'[0-9a-f]{32}')
NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9 _+.-]{0,47}')
LIMIT = 32 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_name(name):
    if not isinstance(name, str) or not NAME.fullmatch(name) or name != name.strip():
        raise ValueError('Use 1–48 letters, numbers, spaces, dots, +, - or _.')
    return name


def catalog(store=STORE):
    if not store.exists():
        return []
    rows = []
    for folder in store.iterdir():
        if ID.fullmatch(folder.name) and (folder / 'manifest.json').is_file():
            rows.append(json.loads((folder / 'manifest.json').read_text(encoding='utf-8')))
    return sorted(rows, key=lambda row: row['created'], reverse=True)


def package(name, controller, checkpoint, steps, mode='economy'):
    if mode not in ('economy', 'management', 'navigation', 'cannon', 'external', 'combined'):
        raise ValueError('Unknown policy')
    manifest = dict(format=1, id=uuid.uuid4().hex, name=check_name(name), created=int(time.time()),
                    mode=mode, timesteps=steps, bot_sha256=digest(controller), policy_sha256=digest(checkpoint))
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for key, data in [('manifest.json', json.dumps(manifest).encode()), ('bot.wz', controller), ('policy.zip', checkpoint)]:
            z.writestr(key, data)
    return out.getvalue()


def unpack(data):
    if len(data) > LIMIT:
        raise ValueError('Package too large')
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if sorted(z.namelist()) != ['bot.wz', 'manifest.json', 'policy.zip'] or sum(i.file_size for i in z.infolist()) > LIMIT:
            raise ValueError('Unexpected package contents')
        manifest = json.loads(z.read('manifest.json'))
        if manifest.get('format') != 1 or not ID.fullmatch(manifest.get('id', '')):
            raise ValueError('Invalid version manifest')
        check_name(manifest.get('name'))
        bot, policy = z.read('bot.wz'), z.read('policy.zip')
        if digest(bot) != manifest.get('bot_sha256') or digest(policy) != manifest.get('policy_sha256'):
            raise ValueError('Package checksum mismatch')
    with zipfile.ZipFile(io.BytesIO(bot)) as z:
        if sorted(z.namelist()) != ['multiplay/skirmish/rbot3.js', 'multiplay/skirmish/rbot3.json']:
            raise ValueError('Unexpected bot files')
        if sum(i.file_size for i in z.infolist()) > LIMIT:
            raise ValueError('Bot files too large')
        script = z.read('multiplay/skirmish/rbot3.js')
        ai = json.loads(z.read('multiplay/skirmish/rbot3.json'))
        if ai['AI']['js'] != 'rbot3.js':
            raise ValueError('Unexpected bot entry point')
    return manifest, script, json.dumps(ai).encode(), policy, bot


def install(data, store=STORE):
    manifest, script, ai, policy, bot = unpack(data)
    target = store / manifest['id']
    if target.exists():
        if (target / 'manifest.json').exists() and json.loads((target / 'manifest.json').read_text()) == manifest:
            return manifest
        raise ValueError('Version ID already exists')
    if any(r['name'].casefold() == manifest['name'].casefold() for r in catalog(store)):
        raise ValueError('A version with that name already exists')
    store.mkdir(parents=True, exist_ok=True)
    pending = store / ('.pending-' + uuid.uuid4().hex)
    pending.mkdir()
    for name, content in [('rbot3.js', script), ('rbot3.json', ai), ('policy.zip', policy),
                          ('bot.wz', bot), ('manifest.json', json.dumps(manifest).encode())]:
        (pending / name).write_bytes(content)
    pending.rename(target)
    return manifest


def exists(version, store=STORE):
    return version == '' or bool(isinstance(version, str) and ID.fullmatch(version) and
                                 (store / version / 'manifest.json').is_file())


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != 'import':
        raise SystemExit('Usage: bot_versions.py import PACKAGE')
    path = Path(sys.argv[2])
    if path.stat().st_size > LIMIT:
        raise SystemExit('Package too large')
    print(json.dumps(install(path.read_bytes())))
