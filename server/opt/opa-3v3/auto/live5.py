"""Online T6. The internal LIVE5 transport stays compatible with the lobby. Frozen feature encoders, per-match policy gradients on the output layers."""
from pathlib import Path
from replay_limits import qualifies_ms
import collections, hashlib, json, logging, math, os, secrets, shutil, threading

ROOT = Path('/var/lib/rblab')
APP = Path(__file__).resolve().parents[1]
GAME_MAP = 'RO_1v1Full_FIX'
MAP_HASH = '549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
ENGINE_HASH = '819344d3ae3f5bdd7a836c37664982d67d14df63fbbc867a063f2dbc0dbac43b'
SEED = json.loads(Path(__file__).with_name('live-seed.json').read_bytes())
T, E, KEYS = SEED['timing'], SEED['extra'], SEED['keys']
LOCK = threading.RLock()
LIMIT = 65536
MAX_DRIFT = .12
PREFIX, END = '__REPORTextended__', '__ENDREPORTextended__'
FAULT = None


def engine():
    path = APP/'live5'/'engine'
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != ENGINE_HASH:
            raise OSError('Invalid live player')
    return path


def require(valid):
    if not valid:
        raise ValueError('Invalid live data')


def finite(x):
    return type(x) in (int,float) and math.isfinite(x) and abs(x) < 1000000


def compact(obj):
    return json.dumps(obj, allow_nan=False, separators=(',', ':'))


def initial():
    # One timing vector per phase, three action vectors per extra head.
    weights = {'timing'+str(i): [[T['c'][i]]+[r[i] for r in T['head']+T['skip']]] for i in range(2)}
    for k in KEYS:
        weights[k] = [[b]+r for b,r in zip(E['c'][k],E['out'][k])]
    return dict(origin=SEED['source'], weights=weights, games=0, wins=0, updates=0, seen=[], baseline=0.0)


ORIGIN = initial()
def check(d):
    require(d.keys()==ORIGIN.keys() and d['origin']==ORIGIN['origin'])
    require(all(type(d[k]) is int and 0 <= d[k] < 2**60 for k in ('games','wins','updates')))
    require(max(d['wins'],d['updates']) <= d['games'] and finite(d['baseline']) and abs(d['baseline'])<=1.26)
    require(type(d['seen']) is list and len(d['seen'])<=128 and
            all(isinstance(h,str) and len(h)==32 for h in d['seen']))
    require(d['weights'].keys()==ORIGIN['weights'].keys())
    for k,rows in ORIGIN['weights'].items():
        for x,y in zip(d['weights'][k],rows,strict=True):
            require(all(finite(a) and abs(a-b)<=MAX_DRIFT+1e-9 for a,b in zip(x,y,strict=True)))
    return d


def read():
    path = ROOT/'live6.json'
    if not path.exists():
        require(not (ROOT/'live6.prev').exists())
        return initial()
    require(path.stat().st_size <= LIMIT)
    return check(json.loads(path.read_bytes()))


def write(d):
    data = compact(check(d)).encode()
    require(len(data)<=LIMIT)
    if shutil.disk_usage(ROOT).free < 2*1024**2:
        raise OSError('Low profile space')
    path, tmp, prev = [ROOT/('live6.'+suffix) for suffix in ('json','tmp','prev')]
    with tmp.open('wb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    if path.exists():
        # Link last good state before replacement. One writer under LOCK.
        prev.unlink(missing_ok=True)
        os.link(path,prev)
    os.replace(tmp,path)
    if os.name=='posix':
        fd=os.open(ROOT,os.O_RDONLY|os.O_DIRECTORY)
        try: os.fsync(fd)
        finally: os.close(fd)


def summary():
    with LOCK:
        try:
            d=read()
            return dict(ready=not FAULT, **{k:d[k] for k in ('games','wins','updates')})
        except Exception:
            return dict(ready=False)


def bank(w, rng, tag):
    a,b = [w['timing'+str(i)][0] for i in range(2)]
    pairs = list(map(list,zip(a,b)))
    cut = 1 + len(T['head'])
    data = [*rng,tag,pairs[1:cut],pairs[cut:],pairs[0]]
    for k in KEYS:
        data.extend([[row[1:] for row in w[k]],[row[0] for row in w[k]]])
    raw = compact(data)
    require(len(data)==28 and len(raw)<64000)
    return raw


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def encode(net,x):
    require(len(x)==len(net['w'][0]) and all(map(finite,x)))
    return [1.]+[math.tanh(b+dot(r,x)) for b,r in zip(net['b'],net['w'])]


class Session:
    """A client holds a frozen policy, eleven pending proposals and fixed-size sums. No logs."""
    def __init__(self, joined=False):
        with LOCK:
            self.w = read()['weights']
        self.rng = [secrets.randbelow(2147483646)+1 for _ in range(2)]
        tag = secrets.randbits(51)
        self.prefix = 'LIVE5/'+str(tag)+'/'
        self.payload = bank(self.w,self.rng,tag)
        self.joined, self.slot = joined, None
        self.invalid = self.closed = False
        self.lock = threading.RLock()
        self.pending, self.last = {}, {}
        self.seq = self.phase = self.waves = 0
        self.clock = -10000
        self.grad = {}
        self.n = collections.Counter()

    def draw(self,i,u):
        v=self.rng[i]*16807%2147483647
        require(abs(u-v/2147483647)<1e-10)
        self.rng[i]=v

    def add(self,k,h,errors):
        if k not in self.grad:
            self.grad[k]=[[0.]*len(h) for _ in errors]
        for row,err in zip(self.grad[k],errors,strict=True):
            for j,v in enumerate(h):
                row[j]+=v*err
        self.n[k]+=1

    def record(self,event,row):
        if event=='START':
            slot,width,height,y=row
            require(self.slot is None and slot in (0,1) and (self.joined or slot==0))
            require(width>0 and height>0 and 0<=y<height)
            self.slot=slot
            return
        require(self.slot is not None and 0 <= row[0] <= 7200000)
        if event=='T5P':
            t,i,k,a,x,p,u=row
            require(i==self.seq+1 and k in KEYS and t>=self.last.get(k,0))
            self.draw(1,u)
            h=encode(E,x)
            z=[dot(r,h) for r in self.w[k]]
            ex=[math.exp(v-max(z)) for v in z]
            require(all(abs(v/sum(ex)-q)<1e-8 for v,q in zip(ex,p,strict=True)))
            require(a==int(u>=p[0])+int(u>=p[0]+p[1]))
            self.seq=i
            self.last[k]=t+E['period'][k]
            self.pending[k]=(t,i,h,[(j==a)-q for j,q in enumerate(p)])
        elif event=='T5U':
            t,i,k=row
            start,idx,h,errors=self.pending.pop(k)
            require(i==idx and start<=t<self.last[k])
            self.add(k,h,errors)
        elif event=='TIMING':
            t,phase,x,p,u,flip,action,released,wave=row
            require(t>=self.clock+10000 and phase==self.phase)
            self.draw(0,u)
            k='timing'+str(phase)
            h=encode(T,x)+x
            z=dot(self.w[k][0],h)
            y=1/(1+math.exp(-max(-700,z)))
            require(abs(p-(.003+.994*y))<1e-8 and flip==int(u<p))
            require(action==(('hold','attack'),('continue','withdraw'))[phase][flip])
            self.phase^=flip
            self.waves+=int(action=='attack')
            require(released==self.phase and wave==self.waves)
            self.clock=t
            self.add(k,h,[(flip-p)*.994*y*(1-y)/(p*(1-p))])
        else:
            raise ValueError('Unexpected event')

    def feed(self,line):
        global FAULT
        if self.joined and line.startswith('RBEND '+PREFIX) and line.rstrip().endswith(END):
            try:
                report=json.loads(line.strip()[len('RBEND '+PREFIX):-len(END)])
                self.finish(report)
            except (ValueError,RecursionError):
                logging.warning('Malformed client result')
            return
        if not line.startswith(self.prefix):
            return
        with self.lock:
            if self.closed or self.invalid:
                return
            try:
                require(len(line)<4096)
                kind,raw=line[len(self.prefix):].split('@',1)
                self.record(kind,json.loads(raw))
            except Exception:
                self.invalid=True
                FAULT='decision'
                logging.warning('Discarded inconsistent policy stream at proposal %d',self.seq)

    def finish(self,report):
        global FAULT
        with self.lock, LOCK:
            if self.closed or self.invalid or self.slot is None:
                return False
            try:
                game=report['game']
                players=sorted(report['playerData'],key=lambda p:p['index'])
                if (not qualifies_ms(report.get('gameTime'))
                    or game.get('mapHash')!=MAP_HASH or game.get('mapName')!=GAME_MAP
                    or game.get('maxPlayers')!=2 or game.get('mods') or game.get('multiTechLevel')!=1
                    or game.get('baseType')!=2 or game.get('powerType')!=2 or game.get('alliancesType')!=0
                    or game.get('scavengers')!=0 or game.get('cheated',True) or game.get('timeout',True)
                    or not 0<game['startDate']<report['endDate']
                    or [p['index'] for p in players]!=[0,1] or any(p.get('ai') for p in players)
                    or sorted(p['usertype'] for p in players)!=['loser','winner']):
                    return False
                me=players[self.slot]
                if me['name']!='RBot' or not players[1-self.slot]['name'].strip(): return False
                kills,lost,structures,ruins=(me[k] for k in ('kills','droidsLost','structureKills','structuresLost'))
                require(all(type(v) is int and 0<=v<1000000 for v in (kills,lost,structures,ruins)))
                won=me['usertype']=='winner'
                reward=(1 if won else -1)+.15*math.tanh((kills-lost)/120)+.10*math.tanh((structures-ruins)/40)
                uid=hashlib.sha256(compact([MAP_HASH,game['startDate'],report['endDate']]).encode()).hexdigest()[:32]
            except (KeyError,ValueError,TypeError,AttributeError):
                return False
            self.closed=True
            try:
                current=read()
                if uid in current['seen']: return False
                current['seen']=(current['seen']+[uid])[-128:]
                current['games']+=1
                current['wins']+=int(won)
                # Single online step with a running reward baseline instead of
                # replaying lab batches. No backprop into the shared encoders.
                changed=False
                if self.grad:
                    advantage=reward-.85*current['baseline']
                    for k,rows in self.grad.items():
                        norm=math.sqrt(sum(dot(r,r) for r in rows))
                        step=.006*advantage/max(math.sqrt(self.n[k]),norm)
                        for r,g,base in zip(current['weights'][k],rows,ORIGIN['weights'][k]):
                            for j,v in enumerate(g):
                                old=r[j]
                                r[j]=max(base[j]-MAX_DRIFT,min(base[j]+MAX_DRIFT,old+step*v))
                                changed |= r[j]!=old
                    current['baseline']=.95*current['baseline']+.05*reward
                current['updates']+=int(changed)
                write(current)
                FAULT=None
                logging.info('Live policy games=%d updates=%d receipts=%d',
                             current['games'],current['updates'],sum(self.n.values()))
                return changed
            except Exception:
                FAULT='save'
                logging.error('Live policy write failed. Last checkpoint retained.')
                return False


def boot(proc, joined=False):
    """One local pipe reply when the native player requests its script."""
    try:
        with proc.stdin as pipe:
            session=Session(joined)
            data=session.payload+'\n'
            pipe.write(data.encode('ascii') if joined else data)
            pipe.flush()
        return session
    except Exception:
        logging.error('Unable to initialise the live policy')
        if proc.poll() is None:
            proc.terminate()
        return None

