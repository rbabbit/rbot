"""Read-only summaries of recorded lab runs. No engine or model mutation."""
import hashlib
import json
import zipfile
import re
import time
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNS = Path('C:/llama/wz-runs').resolve()
MODES = ('economy', 'research', 'management', 'navigation', 'cannon', 'external', 'combined')


def tail(path, size=262144):
    try:
        with path.open('rb') as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - size))
            return f.read().decode('utf-8', errors='replace')
    except OSError:
        return ''


def safe_job(value):
    try:
        p = Path(value).resolve()
        return p if p.parent == RUNS and re.fullmatch(r'(economy|research|management|navigation|cannon|external|combined|bench)-[0-9a-f]{32}', p.name) else None
    except (TypeError, OSError, ValueError):
        return None


@lru_cache(maxsize=256)
def report_info(job_name, stamp):
    log = tail(Path(job_name) / 'engine.log', 2097152)
    marker = '__REPORTextended__'
    if marker not in log:
        return {}
    try:
        report, _ = json.JSONDecoder().raw_decode(log.split(marker)[-1])
        players = report.get('playerData', [])
        return dict(seconds=report.get('gameTime', 0) // 1000,
                    opponent=players[1].get('ai', {}).get('scriptName', '') if len(players) > 1 else '',
                    replay=(Path(job_name) / 'match.wzrp').is_file())
    except (ValueError, TypeError, IndexError):
        return {}


def history():
    rows = []
    for mode in MODES:
        path = ROOT / (mode + '_results.jsonl')
        if not path.exists():
            continue
        for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
            try:
                row = json.loads(line)
                job = safe_job(row.get('job'))
                if not job:
                    continue
                log = job / 'engine.log'
                stamp = log.stat().st_mtime if log.exists() else 0
                info = report_info(str(job), stamp)
                if mode in ('external','combined'): info['proof']=row
                rows.append(dict(mode=mode, job=job.name, timestamp=stamp,
                                 outcome='timeout' if row.get('timed_out') else {1: 'win', 0: 'draw', -1: 'loss'}.get(row.get('reward'), 'unknown'),
                                 decisions=row.get('decisions'), actions=row.get('actions'),
                                 updated=row.get('weights_changed'), timesteps=row.get('timesteps'), **info))
            except (ValueError, OSError, TypeError):
                continue
    return sorted(rows, key=lambda r: r['timestamp'], reverse=True)


def benchmarks():
    rows=[]
    for line in tail(ROOT/'external_bench.jsonl').splitlines():
        try:
            record=json.loads(line)
            job=safe_job(record['job'])
            if job and job.name.startswith(('bench-','external-')):
                record.update(job=job.name,replay=(job/'match.wzrp').is_file())
                rows.append(record)
        except (KeyError,ValueError,TypeError):
            continue
    return rows


def checkpoints():
    snapshot={}
    for mode in MODES:
        path=ROOT/(mode+'_policy.zip')
        try:
            with path.open('rb') as stream:
                digest=hashlib.file_digest(stream,'sha256').hexdigest()
                with zipfile.ZipFile(stream) as archive:
                    # Only read the metadata. Do not deserialize model objects.
                    steps=json.loads(archive.read('data'))['num_timesteps']
            snapshot[mode]=dict(hash=digest,steps=steps)
        except FileNotFoundError:
            snapshot[mode]=None
        except (OSError,KeyError,ValueError,zipfile.BadZipFile):
            snapshot[mode]=dict(error=True)
    return snapshot


def live(mode, running, started=None):
    if not running:
        return None
    try:
        jobs = [p for p in RUNS.glob(mode + '-*') if safe_job(str(p)) and (p / 'engine.log').is_file()]
        if not jobs:
            return None
        job = max(jobs, key=lambda p: (p / 'engine.log').stat().st_mtime)
        stamp = (job / 'engine.log').stat().st_mtime
        if (started and stamp < started) or time.time() - stamp > 120:
            return None
        log = tail(job / 'engine.log')
        times = re.findall(r'Game State \[gameTime: (\d+)\]', log)
        tag = {'economy': 'ECON_STEP@', 'research': 'NEURAL_STEP@', 'management': 'MANAGE_STEP@',
               'navigation': 'NAV_STEP@', 'cannon': 'NAV_STEP@', 'external':'LAB_ACK@','combined':'LAB_ACK@'}[mode]
        steps = []
        for line in log.splitlines():
            if tag in line:
                try:
                    steps.append(json.JSONDecoder().raw_decode(line.split(tag, 1)[1])[0])
                except ValueError:
                    pass
        last = steps[-1] if steps else None
        if mode in ('external','combined') and last:
            frames=[line[8:] for line in log.splitlines() if line.startswith('LAB_OBS@')]
            for frame in reversed(frames):
                try:
                    obs=json.loads(frame)
                    if obs.get('seq',last['seq'])!=last['seq']: continue
                    last.update({k:obs[k] for k in ('power','units','enemies','gates') if k in obs})
                    break
                except ValueError: pass
            return dict(job=job.name,seconds=last['time']//1000,recent_samples=last['seq'],
                        last=last,age_seconds=max(0,int(time.time()-stamp)))
        return dict(job=job.name, seconds=last['time']//1000 if last and 'time' in last else int(times[-1])//1000 if times else None,
                    recent_samples=len(steps), last=last, age_seconds=max(0, int(time.time() - stamp)))
    except OSError:
        return None
