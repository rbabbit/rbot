"""Run the new series on the completion event of the previous one. No status polling."""
from battle import base, PREVIOUS, ROOT, install, ar, exp, rank
from fieldboard import Board
import ctypes, json, threading, traceback, urllib.request

def new_seed(old):
    seed = old['seed']
    assert seed['fixture']==exp.FIXTURE and seed['parent']==exp.PARENT
    records=old['results']
    if len(records)!=500 or {r['num'] for r in records}!=set(range(1,501)):
        raise ValueError("Incomplete first series")
    if len({r['replay'] for r in records})!=500:
        raise ValueError("Duplicate first-series replay")
    return dict(seed=dict(seed,history=seed['history']+[r for r in records if r['learned']]),results=[])

def event_complete(stream):
    for line in stream:
        if not line.startswith(b'data: '):continue
        # Ignore live scores. Only the runner's terminal events can release the queue.
        if line.startswith(b'data: {"phase":"Complete"'):
            data=json.loads(line[6:])
            if data['total']!=500 or len(data['results'])!=500 or data['active']:
                raise ValueError("Inconsistent completion event")
            return
        if line.startswith(b'data: {"phase":"Stopped'):
            raise RuntimeError('First series stopped before completion')
    raise ConnectionError('Completion event stream disconnected')

def wait_for_first():
    marker = PREVIOUS/'next-strategy.json'
    # A completed series may predate this process, including on resume.
    if marker.exists():return
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open('http://127.0.0.1:11632/events',timeout=None) as response:
            if response.headers.get_content_type()!='text/event-stream':
                raise ValueError("Unexpected first-series response")
            print('Subscribed to completion. Battlefield board http://127.0.0.1:11633/',flush=True)
            event_complete(response)
    except OSError:
        if not marker.exists():raise
    if not marker.is_file():raise RuntimeError('Expected the first series completion file')

def choose(*args):
    pick=rank(*args)
    active={a['layout'] for a in base.board.active.values()}
    pick['ranked']=[o for o in pick['ranked'] if o['plan']['layoutId'] not in active]
    return pick

def worker():
    keep=ctypes.windll.kernel32.SetThreadExecutionState
    try:
        memory=ROOT/'memory.json'
        if not memory.exists():
            wait_for_first()
            store=new_seed(ar.read(PREVIOUS/'memory.json'))
            base.atomic(memory,store)
        base.board.status("Preparing battlefield games")
        keep(0x80000001)
        install()
        base.rank=choose
        base.series()
    except BaseException as ex:
        (ROOT/'runner-error.txt').write_text(traceback.format_exc(),encoding='utf8')
        traceback.print_exc()
        base.board.status('Stopped · '+(str(ex) or type(ex).__name__)[:140])
    finally:
        keep(0x80000000)

def main():
    ROOT.mkdir(exist_ok=True)
    base.board=Board(ROOT,500,8)
    assert base.GOAL==500 and base.WIDTH==8
    server=base.board.server()
    threading.Thread(target=worker,daemon=True).start()
    server.serve_forever()

if __name__=='__main__':main()
