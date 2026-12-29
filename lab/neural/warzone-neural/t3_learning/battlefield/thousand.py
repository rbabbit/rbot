"""Start a fresh 1,000-match T3 Battlefield series from the interrupted strategy run."""
import battle
from battle import base, PREVIOUS, ar, exp
from relay import choose
from fieldboard import Board
from pathlib import Path
import json, zipfile, ctypes, threading, traceback

DEST = PREVIOUS.parent / 'battlefield-1000'
COUNT = 1000

def seed_from_stopped_run():
    store = ar.read(PREVIOUS/'memory.json')
    seed = store['seed']
    assert seed['fixture']==exp.FIXTURE and seed['parent']==exp.PARENT
    done = store['results']
    known = {r['version'] for r in done}
    assert len(known)==len(done)
    verified = [r for r in done if r['learned']]
    # A native game may have completed just before the old worker was stopped.
    # Audit completed files only. No engine gets started by this recovery path.
    closed = [p for p in PREVIOUS.glob('match*/match-*.json') if p.parent.name not in known]
    if closed:
        model = exp.check_source()
        old = exp.ROOT
        try:
            exp.ROOT = exp.verify.ROOT = PREVIOUS
            for p in sorted(closed):
                r = ar.read(p)
                assert r['version']==p.parent.name
                job = Path(r['job'])
                result = ar.read(job/'outcome.json')
                assert r['outcome']==ar.base.terminal_reward(result)
                with zipfile.ZipFile(p.parent/'bot.wz') as z:
                    meta=json.loads(z.read('multiplay/skirmish/rbot3.js').decode().split('=',1)[1].split(';\n',1)[0])['strategy']
                pick=ar.read(p.parent/'selection.json')
                try:
                    audit=battle.old_verify(r,meta,model)
                except Exception:
                    traceback.print_exc()
                    continue
                verified.append(dict(r,num=meta['iteration'],plan=meta['plan'],context=pick['context'],
                    learned=True,enemy=audit['enemy'],adherence=audit['adherence'],actual_mix=audit['actual_mix'],
                    reward=base.utility(r['outcome'],r['score']),trained_through=meta['historyHash']))
        finally:
            exp.ROOT = exp.verify.ROOT = old
    history = seed['history']+verified
    assert len({r['replay'] for r in history})==len(history)
    print('Verified prior matches carried over:',len(verified),'plus practice:',len(seed['history']),flush=True)
    return dict(seed=dict(seed, history=history),results=[])

def worker():
    keep=ctypes.windll.kernel32.SetThreadExecutionState
    keep(0x80000001)
    try:
        memory=DEST/'memory.json'
        if not memory.exists():
            base.atomic(memory,seed_from_stopped_run())
        battle.install()
        base.rank=choose
        base.series()
    except BaseException as err:
        (DEST/'runner-error.txt').write_text(traceback.format_exc(),encoding='utf8')
        traceback.print_exc()
        base.board.status('Stopped · '+(str(err) or type(err).__name__)[:140])
    finally:
        keep(0x80000000)

def main():
    DEST.mkdir(exist_ok=True)
    battle.ROOT=base.ROOT=exp.ROOT=exp.verify.ROOT=ar.HOUR=DEST
    base.GOAL=COUNT
    base.WIDTH=8
    base.board=Board(DEST,COUNT,base.WIDTH)
    base.board.status('Preparing 1,000 Battlefield games')
    server=base.board.server()
    threading.Thread(target=worker,daemon=True).start()
    server.serve_forever()

if __name__=='__main__':main()
