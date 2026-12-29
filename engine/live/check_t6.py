"""Verify the T6 recovery files and play back decision messages without learning or launching games."""
from pathlib import Path
import hashlib, json, re, sys, tempfile, zipfile
from unittest.mock import patch

root = Path(__file__).resolve().parents[2]
trial = root/'lab/neural/t6-scout-120'
sys.path.insert(0, str(root/'server/opt/opa-3v3/auto'))
import live5 as live


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def script(path):
    with zipfile.ZipFile(path) as archive:
        return archive.read('multiplay/skirmish/t4.js').decode()


def check():
    assert __debug__
    for step in (0, 8, 16):
        base = trial/f'checkpoints/{step:03d}'
        meta = read(base/'identity.json')
        assert meta['through'] == step and meta['bot'] == sha(base/'T6.wz')
        assert meta['state'] == sha(base/'state.json')
    state = read(base/'state.json')
    assert live.SEED['source'] == meta['bot'] == read(trial/'finished.json')['checkpoint']['bot']
    assert state['extra'] == live.E and state['timing']['net'] == live.T
    results = read(trial/'results.json')
    assert [r['idx'] for r in results] == list(range(1, 21))
    assert len({r['replay'] for r in results}) == len({r['seed'] for r in results}) == 20
    assert [i for batch in read(trial/'training.json') for i in batch['games']] == list(range(1, 17))
    template = script(base/'T6.wz')
    pattern = r"let (timingRandom|t5Rand)=([0-9]+);"
    for r in results:
        i = r['idx']
        folder = trial/f'game{i:02d}'
        assert r['bot'] == sha(folder/'T6.wz') and r['replay'] == sha(trial/f'replays/{i}.wzrp')
        assert r == read(folder/'verified.json')
        assert r['phase'] == ('train' if i <= 16 else 'eval')
        if i <= 16:
            continue
        code = script(folder/'T6.wz')
        seeds = dict(re.findall(pattern, code))
        assert re.sub(pattern, '', code) == re.sub(pattern, '', template) and r['through'] == 16
        s = live.Session()
        s.rng = [int(seeds[k]) for k in ('timingRandom', 't5Rand')]
        s.feed(s.prefix+'START@[0,37,150,16]')
        events = read(folder/'decisions.json')['t6']
        for name in ('TIMING', 'T5P', 'T5U'):
            # Independent random streams. For equal times process proposals before receipts.
            assert events[name]
        stream = [(row[0], kind, row) for kind in ('TIMING','T5P','T5U') for row in events[kind]]
        for _, kind, row in sorted(stream, key=lambda v: v[0]):
            value = row[:3] if kind == 'T5U' else row
            s.feed(s.prefix + kind + '@' + live.compact(value))
            assert not s.invalid, (i, kind, row[:3])
        assert sum(s.n.values()) == len(events['TIMING']) + len(events['T5U'])
        assert s.n['scout'] and s.n['support']
        print('Verified frozen game', i, 'scout', s.n['scout'], 'support', s.n['support'])
    assert live.read() == live.initial() and not any(live.ROOT.iterdir())


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as temp, patch.object(live,'ROOT',Path(temp)):
        check()
