"""Read-only summaries of recorded lab runs. No engine or model mutation."""
import json
import re
import time
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNS = Path('C:/llama/wz-runs').resolve()
MODES = ('economy', 'research', 'management', 'navigation', 'cannon', 'external')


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
        return p if p.parent == RUNS and re.fullmatch(r'(economy|research|management|navigation|cannon|external)-[0-9a-f]{32}', p.name) else None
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
                if mode=='external': info['proof']=row
                rows.append(dict(mode=mode, job=job.name, timestamp=stamp,
                                 outcome={1: 'win', 0: 'draw', -1: 'loss'}.get(row.get('reward'), 'unknown'),
                                 decisions=row.get('decisions'), actions=row.get('actions'),
                                 updated=row.get('weights_changed'), timesteps=row.get('timesteps'), **info))
            except (ValueError, OSError, TypeError):
                continue
    return sorted(rows, key=lambda r: r['timestamp'], reverse=True)


def live(mode, running):
    if not running:
        return None
    try:
        jobs = [p for p in RUNS.glob(mode + '-*') if safe_job(str(p)) and (p / 'engine.log').is_file()]
        if not jobs:
            return None
        job = max(jobs, key=lambda p: (p / 'engine.log').stat().st_mtime)
        stamp = (job / 'engine.log').stat().st_mtime
        if time.time() - stamp > 120:
            return None
        log = tail(job / 'engine.log')
        times = re.findall(r'Game State \[gameTime: (\d+)\]', log)
        tag = {'economy': 'ECON_STEP@', 'research': 'NEURAL_STEP@', 'management': 'MANAGE_STEP@',
               'navigation': 'NAV_STEP@', 'cannon': 'NAV_STEP@', 'external':'LAB_ACK@'}[mode]
        steps = []
        for line in log.splitlines():
            if tag in line:
                try:
                    steps.append(json.JSONDecoder().raw_decode(line.split(tag, 1)[1])[0])
                except ValueError:
                    pass
        last = steps[-1] if steps else None
        if mode=='external' and last:
            frames=[line[8:] for line in log.splitlines() if line.startswith('LAB_OBS@')]
            for frame in reversed(frames):
                try:
                    last['power']=json.loads(frame)['power']
                    break
                except ValueError: pass
            return dict(job=job.name,seconds=last['time']//1000,recent_samples=last['seq'],
                        last=last,age_seconds=max(0,int(time.time()-stamp)))
        return dict(job=job.name, seconds=int(times[-1]) // 1000 if times else None,
                    recent_samples=len(steps), last=last, age_seconds=max(0, int(time.time() - stamp)))
    except OSError:
        return None
