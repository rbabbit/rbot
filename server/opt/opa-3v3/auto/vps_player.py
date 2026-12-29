import banter, hashlib
import motion
from rematch import Rematch
import policy
import json, os, re, shutil, subprocess, tempfile, threading, time
from pathlib import Path

APP = Path('/opt/rbot-player47')
GAME = Path('/opt/opa-3v3')
GATE = GAME/'rematch-6efedf82'
def gate_source():
    source=(GATE/'controller.js').read_bytes()
    if hashlib.sha256(source).hexdigest()!='696ef831e5ff302f18d04b904eb8f8a70b239ba3dcad04578d4c7bfd5f65d686':
        raise ValueError('GateHold controller mismatch')
    return source

VTOL=GAME/'vtol-4211f428'
def vtol_source():
    code=(VTOL/'controller.js').read_bytes()
    if hashlib.sha256(code).hexdigest()!='b9e4e0f95180b14c1544b8cb8e8f7ea932ec8be946c5e6c06c04de71e2bb0635':
        raise ValueError('VTOL controller mismatch')
    return code

def player_engine(style):
    if style=='vtol':
        binary=VTOL/'engine'
        if hashlib.sha256(binary.read_bytes()).hexdigest()!='4211f4284f8217fea621546cf69fe61d8a8ef307daa7d31e3898d71245a8dd4d':
            raise ValueError('VTOL client mismatch')
        return binary
    if style!='gatehold':
        return motion.APP/motion.FILES[style][1]
    binary=GATE/'engine'
    if hashlib.sha256(binary.read_bytes()).hexdigest()!='6efedf8275d7d5038079fd3dccf116e28f654a334e8ad0721d0b7df10df39b5e':
        raise ValueError('GateHold client mismatch')
    return binary

ID = re.compile('[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}')
URL = 'https://wzlobby.wz2100.net/lobby/api/v1/games'

def listings():
    data = subprocess.check_output(['curl','-fsS','--max-time','8','--max-filesize','2097152',
        '-H','Origin: wz2100://wz2100.net','-H','Accept: application/jsonl',
        '-e','https://github.com/Warzone2100/warzone2100?wz_internal=list',
        '-A','Warzone2100/4.7.0 (RBot lobby)',URL],timeout=10)
    rows=[]
    for line in data.splitlines():
        try:
            g=json.loads(line)
            if not ID.fullmatch(g.get('id','')):continue
            m=g['players']['max']
            n=g['players'].get('cur',0)
            if not isinstance(m,int) or not isinstance(n,int) or not 0<=n<=m<=10:continue
            reason=('Version' if g['netv']!=[16384,104] else 'Password' if g.get('private')
                    else 'Mods' if g.get('mods') else 'Full' if n>=m else '1v1 only' if m!=2 else '')
            rows.append(dict(id=g['id'],name=str(g['name'])[:96],map=str(g['map'][0])[:80],
                       host=str(g['host']['name'])[:50],players=f'{n}/{m}',reason=reason))
        except (ValueError,KeyError,TypeError,IndexError,AttributeError):
            continue
    return sorted(rows,key=lambda r:bool(r['reason']))

DENIED = 'HOST_DISALLOWED_JOIN_SOURCE'
def failure_note(line):
    for code,msg in [
        (DENIED,'The host blocks this VPS provider. Choose another room.'),
        ('GAME_NOT_FOUND','The room is no longer listed. Refresh the games.'),
        ('CAPTCHA_REQUIRED','The lobby requires interactive verification.'),
        ('RATE_LIMITED','The lobby rate limit was reached. Please wait before retrying.'),
        ('HOST_NOT_ACCESSIBLE','The host is unreachable. Choose another room.'),
        ('GAME_FULL','The room is full.'),
        ('[ip4] Could Not Connect','Could not connect to the lobby server.')]:
        if code in line:return msg
    return 'The join failed. Refresh the games and check the host settings.'

class Player:
    def __init__(self):
        self.proc=None
        self.rows=[]
        self.error=''
        self.scanning=False
        self.checked=self.attempt=0
        self.note='Choose a 1v1 game where the host allows bots.'
        self.phase='Idle'
        self.target=''
        self.lock=threading.Lock()
        self.denied={}
        self.previous=Path('/var/lib/opa-3v3/last-denial')
        try:
            gid,stamp,title=self.previous.read_text().splitlines()
            if time.time()-float(stamp)<1800:
                self.denied={i:float(stamp)+1800 for i in gid.split(",") if ID.fullmatch(i)}
                self.note=title+': '+failure_note(DENIED)
        except (OSError,ValueError):pass

    def mark_rows(self,rows):
        self.denied={k:t for k,t in self.denied.items() if t>time.time()}
        self.rows=[dict(r,reason='VPS blocked') if r['id'] in self.denied else r for r in rows]
        self.rows.sort(key=lambda r:bool(r['reason']))

    def snapshot(self):
        with self.lock:
            return dict(active=self.proc is not None,phase=self.phase,note=self.note,target=self.target,
                        rows=self.rows,scanning=self.scanning,error=self.error,checked=self.checked)

    def scan(self):
        with self.lock:
            if self.scanning or time.time()-self.attempt<10:return
            self.attempt=time.time()
            self.scanning=True
        def worker():
            try:
                rows=listings()
                with self.lock:
                    self.mark_rows(rows)
                    self.checked=time.time()
                    self.error=''
            except Exception:
                with self.lock:
                    self.error='Game list unavailable. Refresh to retry.'
                    self.rows=[]
            finally:
                with self.lock:self.scanning=False
        threading.Thread(target=worker,daemon=True).start()

    def start(self,game_id,style='original-repair'):
        if style not in ('original','original-repair','gatehold','vtol'):return False
        with self.lock:
            if self.proc or self.scanning or time.time()-self.checked>60:return False
            row=next((r for r in self.rows if r['id']==game_id and not r['reason']),None)
            if not row or not ID.fullmatch(game_id):return False
        if int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])<210000:
            self.note='Low VPS memory. Try again later.'
            return True
        self.home=tempfile.TemporaryDirectory(prefix='rbot-',dir=policy.ROOT)
        home=Path(self.home.name)
        try:
            (home/'maps').mkdir()
            shutil.copyfile(GAME/'2c-RO_1v1Full_FIX.wz',home/'maps/2c-RO_1v1Full_FIX.wz')
            (home/'config').write_text('[General]\nplayerName=RBot\nportMapping=0\nlobbyserver=https://wzlobby.wz2100.net/lobby\n')
            learner=None if style=='vtol' else Rematch(True) if style=='gatehold' else motion.Learner(style,True)
            binary=player_engine(style)
            cmd=[str(binary),'--headless','--nosound','--portmapping=false',
                 '--datadir='+str(GAME/'data'),'--configdir='+str(home),'--lobbyjoin='+game_id]
            cmd.append("--gamelog-output=cmdinterface")
            self.proc=subprocess.Popen(cmd,cwd=home,env=dict(os.environ,HOME=str(home),RB_MOTION=learner.table if learner else '',
                LD_LIBRARY_PATH=str(APP/'lib')+':'+str(GAME/'lib')),stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        except Exception:
            self.home.cleanup()
            raise
        try:self.previous.unlink(missing_ok=True)
        except OSError:pass
        self.game_id=game_id
        self.phase='Joining'
        self.target=('vtol' if style=='vtol' else 'flamer+cannon winning bot' if style=='gatehold' else 'RBot Learning' if style=='original-repair' else 'Original')+' · '+row['name']+' · '+row['map']
        self.note='Connecting to the host…'
        self.since=time.monotonic()
        self.last=self.since
        self.ending=''
        threading.Thread(target=self.read,args=(self.proc,learner),daemon=True).start()
        return True

    def read(self,p,learner=None):
        voice=banter.Session() if learner and learner.style=="original-repair" else None
        for raw in p.stdout:
            line=raw.decode('utf8','replace')
            if voice:voice.feed(line)
            if learner:learner.feed(line)
            with self.lock:
                if p is not self.proc or self.ending:continue
                if self.phase=='Joining' and 'Failed to join with error:' in line:
                    if DENIED in line:
                        self.denied[self.game_id]=time.time()+1800
                        self.mark_rows(self.rows)
                        try:self.previous.write_text('\n'.join([",".join(list(self.denied)[-32:]),str(time.time()),' '.join(self.target.splitlines())]))
                        except OSError:pass
                    self.ending=self.target+': '+failure_note(line)
                    self.note=self.ending
                    self.phase='Stopping'
                    self.deadline=time.monotonic()+3
                    p.terminate()
                elif 'RBot ready request in slot' in line:
                    self.phase='Ready sent'
                    self.note='Waiting for the match to start.'
                elif 'RBot loaded in multiplayer slot' in line:
                    self.phase='Loading'
                    self.note='Loading the battlefield…'
                    self.last=time.monotonic()
                elif line.startswith('Game State [gameTime:'):
                    match=re.search(r'gameTime: (\d+)',line)
                    if match:
                        seconds=int(match[1])//1000
                        self.phase='Playing'
                        self.last=time.monotonic()
                        self.note='Match time %d:%02d'%divmod(seconds,60)
                elif 'Headless game completed successfully' in line:
                    self.note='Match finished.'
                elif 'NET_FIREUP was received' in line:
                    self.note='Loading the battlefield…'
                    self.phase='Loading'
                    self.last=time.monotonic()

    def stop(self,reason='RBot stopped.'):
        with self.lock:
            if self.proc and not self.ending:
                self.ending=reason
                self.note='Disconnecting…'
                self.phase='Stopping'
                self.deadline=time.monotonic()+4
                self.proc.terminate()

    def tick(self,now):
        p=self.proc
        if not p:return
        if p.poll() is not None:
            with self.lock:
                self.note=self.ending or ('Match finished.' if self.note=='Match finished.' else
                    'Disconnected from the match.' if self.phase=='Playing' else 'Could not stay connected. Refresh games and try again.')
                self.proc=None
                self.phase='Idle'
                self.target=''
                if self.game_id not in self.denied:
                    self.rows=[]
                    self.checked=self.attempt=0
            self.home.cleanup()
        elif self.ending:
            if now>=self.deadline:p.kill()
        elif self.phase=='Joining' and now-self.since>65:self.stop('Join timed out. Refresh the list.')
        elif self.phase=='Ready sent' and now-self.since>900:self.stop('Lobby wait expired.')
        elif self.phase in ('Playing','Loading') and now-self.last>120:self.stop('No game updates for 120 seconds.')
        elif now-self.since>7200:self.stop('Two-hour session ended.')

