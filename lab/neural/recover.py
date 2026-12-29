"""Check or restore the RBot neural snapshot offline with Python 3.12+."""
from pathlib import Path
from hashlib import sha256
import json, tarfile, argparse, tempfile, shutil

root = Path(__file__).resolve().parent
evidence = root / 'evidence'

def require(test, message):
    if not test:
        raise ValueError(str(message))

def read(name):
    return json.loads((root / name).read_bytes())

def check(path, expected):
    h = sha256()
    with path.open('rb') as src:
        for part in iter(lambda: src.read(1024 * 1024), b''):
            h.update(part)
    require(h.hexdigest() == expected, path)

def restore_bundle(name, dest, games):
    data = read('evidence/' + name + '.json')
    expected = data['files']
    with tempfile.TemporaryFile() as assembled:
        for part, h in data['parts']:
            require(Path(part).name == part, part)
            check(evidence / part, h)
            with (evidence / part).open('rb') as src:
                shutil.copyfileobj(src, assembled)
        assembled.seek(0)
        seen = set()
        with tarfile.open(fileobj=assembled, mode='r|xz') as t:
            for m in t:
                rel = m.name
                require(m.isfile() and rel in expected and rel not in seen, rel)
                seen.add(rel)
                content = t.extractfile(m).read()
                require(sha256(content).hexdigest() == expected[rel], rel)
                if name in games:
                    run, directory, i, f = rel.split('/')
                    require(run == name and directory == 'native', rel)
                    rec = games[run][int(i)]
                    if f == 't4.0.log':
                        require(rec['log'] == expected[rel], rel)
                    elif f == 'outcome.json':
                        require(json.loads(content)['seconds'] == rec['seconds'], rel)
                if dest:
                    out = (dest / rel).resolve()
                    require(out.is_relative_to(dest) and '..' not in Path(rel).parts, rel)
                    out.parent.mkdir(exist_ok=True, parents=True)
                    with out.open('xb') as target:
                        target.write(content)
        require(seen == set(expected), 'Incomplete ' + name)
    print(name, len(seen), 'archived files verified', flush=True)

def verify(dest):
    main = root / 't5-comparison'
    identities = read('t5-comparison/frozen.json')
    check(main/'checkpoints/060/T5.wz', identities['T5']['bot'])
    check(main/'checkpoints/060/state.json', identities['T5']['state'])
    check(main/'t4-frozen/T4.wz', identities['T4']['bot'])
    for path in [main/'checkpoints', root/'t4-timing-500/checkpoints']:
        for identity in path.glob('*/identity.json'):
            d = json.loads(identity.read_bytes())
            check(identity.with_name('T5.wz' if 'state' in d else 'T4.wz'), d['bot'])
            if 'params' in d:
                check(identity.with_name('network.json'), d['params'])
            if 'state' in d:
                check(identity.with_name('state.json'), d['state'])
    for name, h in read('t4-preserved/checksums.json').items():
        for folder in ('t4-preserved','t4-bot'):
            check(root/folder/name, h)
    rows = read('t5-comparison/results.json')
    steps = read('t5-comparison/training.json')
    trained = [r for r in rows if r['phase'] == 'train']
    require(len(trained) == 60 and len(rows) == 100, 'T5 counts')
    require(sorted(trained, key=lambda x:x['slot']) == steps['results'], 'T5 training data')
    require(sorted(i for s in steps['steps'] for i in s['games']) == sorted(r['idx'] for r in trained), 'T5 updates')
    for label in ('T4', 'T5'):
        group = [r for r in rows if r['phase']=='eval' and r['label']==label]
        require(len(group) == 20, label)
        print(label, sum(r['outcome']==1 for r in group), 'wins in', len(group), 'evaluation games')
    versions = list((root/'warzone-neural/bot-versions').glob('*/manifest.json'))
    require(len(versions) == 59, 'Historical neural version count')
    for f in versions:
        record = json.loads(f.read_bytes())
        check(f.with_name('policy.zip'), record['policy_sha256'])
        check(f.with_name('bot.wz'), record['bot_sha256'])
    print('Verified 59 policy and bot pairs', flush=True)
    games = {}
    hashes, seeds = set(), set()
    for run, matches in [('t5-comparison',rows),('t4-timing-500',read('t4-timing-500/training.json')['results'])]:
        games[run] = {r['idx']:r for r in matches}
        for r in matches:
            i = r['idx']
            check(root/run/'replays'/f'{i}.wzrp', r['replay'])
            check(root/run/f'game{i:02}'/(r.get('label','T4')+'.wz'), r['bot'])
            require(r['replay'] not in hashes and r['seed'] not in seeds, (run,i))
            hashes.add(r['replay'])
            seeds.add(r['seed'])
    require(len(hashes) == 256, 'Run counts')
    print('Verified T4 and T5 checkpoints, original T4 fallback and 256 distinct replays', flush=True)
    if dest:
        dest.mkdir(parents=True, exist_ok=False)
    for name in ('t5-comparison','t4-timing-500','legacy'):
        restore_bundle(name, dest, games)
    if dest:
        print('Extracted to', dest)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract', type=Path, help='Write additional archived files to a new folder')
    args = parser.parse_args()
    verify(args.extract.resolve() if args.extract else None)
