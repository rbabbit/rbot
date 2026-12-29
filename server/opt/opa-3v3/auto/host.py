import banter, tempfile, logging
import motion
import rbarchive
import policy,cycle
"""Two independent Warzone processes, at most one in the waiting room."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import queue
import re
import shutil
import signal
import subprocess
import threading
import time
import zipfile
from history import History
from rematch import Rematch
from vps_player import vtol_source, Player, gate_source, player_engine
from maintenance import prune

APP = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(APP))
import bot_versions
VERSION_STORE = APP / 'bot-versions'
ROOT = Path('/var/lib/opa-3v3')
PORTS = (2181, 2182)
# Each decoded chat payload must fit in 255 UTF-8 bytes.
BORDER = '═' * 36
WELCOME = (
    ('OPA 3v3  |  6 Players  |  Fixed Teams',
     '',
     BORDER,
     'WARZONE 2100 — ANDROID EDITION',
     'Experience classic real-time strategy on mobile.'),
    ('Campaign • Skirmish • Tower Rush • Multiplayer',
     'Explore maps, research and Android gameplay stats.'),
    (BORDER,
     'Available on Google Play  |  https://wz2100.uk'),
)


def welcome_commands(identity, key="opa"):
    # Literal backslash-n for chat rows, real newlines between commands.
    rows_by_message = WELCOME
    if key == "rbot":
        rows_by_message = (("RBot 1v1", "Stats  |  https://wz2100.uk/bot", *WELCOME[0][2:]), *WELCOME[1:])
    if key == "rb":
        rows_by_message = (("RB Useful FFA  |  4 Players  |  Free for all", *WELCOME[0][1:]), *WELCOME[1:])
    return '\n'.join('chat direct ' + identity + ' ' + r'\n'.join(rows) for rows in rows_by_message)


MAP = 'Opa-Shtorm-A-FB-3v3'
WZ = f'6c-{MAP}.wz'
DIGEST = '930c682d29d5b6d7d7e9f608a97aa7ad2662886dc52a9e21e2b2fd07191d10a2'


MODES = {
    'rbot': ('RBot 1v1', 'RO_1v1Full_FIX', '2c-RO_1v1Full_FIX.wz',
             '549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40', 2),
    'opa': ('Opa 3v3', MAP, WZ, DIGEST, 6),
    'rb': ('RB Useful FFA', 'RB_Usefull', '4p-RB_Usefull.wz',
           'befe25baf1328d6535645e407def7035cb0e624233fb93ead34a588d49d220ca', 4),
}


def profile_dir(port, key):
    base = ROOT / str(port)
    return policy.ROOT / str(port) if key == "rbot" else base


def prepare():
    for key, (title, level_name, filename, digest, count) in MODES.items():
        src = APP / filename
        if hashlib.sha256(src.read_bytes()).hexdigest() != digest:
            raise ValueError('Map checksum mismatch: ' + filename)
        with zipfile.ZipFile(src) as z:
            level = json.loads(z.read('level.json'))
            if z.testzip() or level['name'] != level_name or level['players'] != count:
                raise ValueError('Wrong map')
        name = key + '.json'
        config = json.loads((APP / name).read_text())
        c, locks = config['challenge'], config['locked']
        if (c['name'], c['map'], c['maxPlayers'], c['spectatorHost']) != (title, level_name, count, True):
            raise ValueError('Unexpected challenge')
        if locks['readybeforefull'] is not False or locks['ai'] is not True or c['blindMode'] != 'none':
            raise ValueError('Human seats and early Ready required')
        if (c['alliances'] != (3 if key == 'opa' else 0) or not locks['alliances'] or not locks['teams']
                or locks['position'] != (key == 'rbot') or c.get('allowPositionChange', True) != (key != 'rbot')):
            raise ValueError('Unexpected team settings')
        for i in range(count):
            expected = dict(position=i, team=i // 3 if key == 'opa' else i)
            if key == 'rbot' and i == 0:
                expected.update(ai='multiplay/skirmish/rbot3.js', difficulty='Medium', name='RBot')
            if config[f'player_{i}'] != expected:
                raise ValueError('Invalid teams')
        for port in PORTS:
            for folder, item in [('autohost', name), ('maps', filename)]:
                dest = profile_dir(port,key) / folder
                dest.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(APP / item, dest / item)
    for port in PORTS:
        bot = profile_dir(port,'rbot')
        scripts = bot / 'multiplay/skirmish'
        scripts.mkdir(parents=True,exist_ok=True)
        for filename in ('rbot3.js','rbot3.json'):
            shutil.copyfile(APP / filename, scripts / filename)
        # Warzone stores the spectator host's name separately from the game title.
        for profile in [ROOT / str(port) / 'config', bot / 'config']:
            configure(profile)


def configure(profile):
    text = profile.read_text() if profile.exists() else '[General]\n'
    text = re.sub(r'(?m)^(?:playerName|hostAutoNotReadyKickSeconds|hostAutoLagKickSeconds)=.*\n?', '', text)
    if '[General]\n' not in text:
        raise ValueError(f'Unexpected profile format in {profile}')
    tmp = profile.with_suffix('.tmp')
    settings = ('[General]\nplayerName=rbabbit\nhostAutoNotReadyKickSeconds=120\n'
                'hostAutoLagKickSeconds=120\n')
    tmp.write_text(text.replace('[General]\n', settings, 1))
    tmp.replace(profile)


def choose_script(home,style,table=None):
    if style not in ('original','original-repair','gatehold','vtol'):
        raise ValueError('Unknown RBot style')
    dest=home/'multiplay/skirmish/rbot3.js'
    stage=dest.with_suffix('.next')
    stage.write_bytes(vtol_source() if style=="vtol" else gate_source() if style=="gatehold" else motion.code(style,table or motion.state(style)['champ']))
    stage.replace(dest)

def version_profile(port, version):
    if not version or not bot_versions.exists(version, VERSION_STORE):
        raise ValueError('Unknown bot version')
    home = profile_dir(port, 'rbot') / 'versions' / version
    home.mkdir(parents=True, exist_ok=True)
    for folder, filename in [('autohost', 'rbot.json'), ('maps', MODES['rbot'][2])]:
        dest = home / folder
        dest.mkdir(exist_ok=True)
        shutil.copyfile(APP / filename, dest / filename)
    manifest = json.loads((VERSION_STORE / version / 'manifest.json').read_text())
    challenge = home / 'autohost/rbot.json'
    config = json.loads(challenge.read_text())
    config['challenge']['name'] = 'RBot 1v1 - ' + manifest['name']
    challenge.write_text(json.dumps(config))
    scripts = home / 'multiplay/skirmish'
    scripts.mkdir(parents=True, exist_ok=True)
    for filename in ('rbot3.js', 'rbot3.json'):
        shutil.copyfile(VERSION_STORE / version / filename, scripts / filename)
    configure(home / 'config')
    return home


def launch(port, events, key='opa', style='original-repair', version=''):
    home = version_profile(port, version) if key=='rbot' and version else profile_dir(port,key)
    if key=='rbot' and not version:
        policy.trim(home)
        learner=None if style=='vtol' else Rematch() if style=='gatehold' else motion.Learner(style)
        choose_script(home,style,learner.table if learner else None)
    else:learner=None
    paired = key=='rbot' and not version and style in ('original-repair','gatehold','vtol')
    config=key
    if paired:
        config='sweep-seat'
        cfg=json.loads((APP/'rbot.json').read_bytes())
        cfg['player_0']={'position':0,'team':0}
        (home/'autohost/sweep-seat.json').write_text(json.dumps(cfg))
    humans = 1 if key == 'rbot' and not paired else MODES[key][4]
    engine = APP / 'wz'
    libs = str(APP / 'lib')
    if key == 'rb':
        engine = APP / 'rb-off/rbot-player'
        libs = str(APP / 'rb-off/lib') + ':' + libs
    p = subprocess.Popen([str(engine), f'--datadir={APP}/data', f'--configdir={home}',
                          f'--autohost={config}.json', f'--gameport={port}', f'--startplayers={humans}',
                          *(['--gametimelimit=90'] if key == 'rbot' else []),
                          '--gamelog-output=cmdinterface', '--portmapping=false', '--enablecmdinterface=stdin', '--headless', '--nosound'],
                         cwd=home, env=dict(os.environ, HOME=str(home), LD_LIBRARY_PATH=libs),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, errors='replace', bufsize=1)


    p.paired=paired
    p.client=None
    p.seat_ok=False
    p.loaded=False
    def companion():
        with tempfile.TemporaryDirectory(prefix='seat-',dir=policy.ROOT) as folder:
            base=Path(folder)
            (base/'maps').mkdir()
            filename=MODES['rbot'][2]
            shutil.copyfile(APP/filename,base/'maps'/filename)
            (base/'config').write_text('[General]\nplayerName=RBot\nportMapping=0\nlobbyserver=http://127.0.0.1:19999\n')
            engine=player_engine(style)
            cmd=[str(engine),'--join=127.0.0.1:'+str(port),'--headless','--nosound','--portmapping=false',
                 '--datadir='+str(APP/'data'),'--configdir='+folder,'--gamelog-output=cmdinterface']
            voice=banter.Session()
            c=subprocess.Popen(cmd,cwd=folder,env=dict(os.environ,HOME=folder,RB_MOTION=learner.table if learner else '',
                LD_LIBRARY_PATH='/opt/rbot-player47/lib:'+str(APP/'lib')),stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
            p.client=c
            def listen():
                with c.stdout:
                    for line in c.stdout:
                        voice.feed(line)
                        if learner and line.startswith(('MOVE5 ','RBPLAN ')):learner.feed(line)
                        if 'RBot ready request in slot 0' in line:
                            print('Sweep client requested ready in seat 0')
                        if 'RBot loaded in multiplayer slot 0' in line:
                            p.loaded=True
                            print('Sweep client loaded into seat 0')
                        if 'RBot ready request in slot 1' in line or 'Failed to join with error:' in line:
                            c.terminate()
            thread=threading.Thread(target=listen,daemon=True)
            thread.start()
            try:
                with p.stdout:
                    consume()
            finally:
                if c.poll() is None:
                    c.terminate()
                    try:c.wait(timeout=3)
                    except subprocess.TimeoutExpired:c.kill()
                c.wait()
                thread.join(2)
    def consume():
        for line in p.stdout:
            if learner and (not paired or (p.loaded and line.startswith('__REPORTextended__'))):
                learner.feed(line)
            if line.startswith(('WZEVENT:', '__REPORTextended__', '__WZROOMSTATUS__', 'WZCMD: stdinReadReady')):
                events.put((p,line.strip()))
    def read():
        try:
            if paired:
                for line in p.stdout:
                    if line.startswith(('WZEVENT:', 'WZCMD: stdinReadReady')):events.put((p,line.strip()))
                    if 'Opening listening socket' in line:
                        companion()
                        break
            else:
                with p.stdout:consume()
        except Exception:
            logging.exception('Room reader failed')
            p.terminate()
        p.wait()
        events.put((p, None))
    threading.Thread(target=read, daemon=True).start()
    return p


class Room:
    def __init__(self, port, proc, key='opa', bot_version=''):
        self.key = key
        self.bot_version = bot_version
        self.registered = self.logged_start = False
        self.started = self.reason = None
        self.names = []
        self.ready = self.spectators = 0
        self.port, self.proc = port, proc
        self.phase = 'opening'
        self.lobby = None
        self.players = None
        self.empty = self.stop_at = self.finished = None
        self.created = time.monotonic()
        self.next_poll = self.created + 5
        self.welcomed = set()

        self.commands_closed = False

    def close_commands(self):
        if self.commands_closed:
            return
        self.commands_closed = True
        try:
            # TextIOWrapper.close retries buffered writes even after a failed flush.
            self.proc.stdin.close()
        except BrokenPipeError:
            pass
        except OSError:
            logging.exception("Room %s command pipe close failed", self.port)

    def send(self, command):
        if self.commands_closed or self.proc.poll() is not None:
            return
        try:
            self.proc.stdin.write(command + '\n')
            self.proc.stdin.flush()
        except BrokenPipeError:
            self.close_commands()
        except (OSError, ValueError):
            logging.exception("Room %s command failed", self.port)

    def stop(self):
        if self.stop_at is None:
            self.stop_at = time.monotonic()
            self.send('shutdown now')

    def tick(self, now):
        if self.stop_at is not None:
            if now - self.stop_at > 15:
                self.proc.kill()
            elif now - self.stop_at > 10:
                self.proc.terminate()
        elif self.finished and now - self.finished >= 15:
            self.stop()
        elif now >= self.next_poll:
            self.send('status')
            self.next_poll = now + 5


class Pool:
    def __init__(self, public_file=None):
        self.public_file = public_file
        self.events = queue.Queue()
        self.cycle=cycle.Cycle()
        self.rooms = {}
        self.player = Player()
        self.version_file = ROOT / 'bot-version'
        saved = self.version_file.read_text().strip() if self.version_file.exists() else ''
        self.bot_version = saved if bot_versions.exists(saved, VERSION_STORE) else ''
        self.style_file=ROOT/'rbot-style'
        self.style=self.style_file.read_text().strip() if self.style_file.exists() else 'original-repair'
        if self.style not in ('original','original-repair','gatehold','vtol'):self.style='original-repair'
        self.stopping = False
        self.delay = ROOT / 'retry-after'
        self.retry = float(self.delay.read_text()) if self.delay.exists() else 0
        self.last = None
        self.history = History(ROOT)
        self.next_prune = dict.fromkeys(PORTS,0)
        self.key, self.enabled = self.history.recover()
        self.enabled = bool(self.enabled)
        self.history.publish(self.public_file)
        self.revision = os.urandom(12).hex()

    def control(self, action, key=None, style='original-repair', bot_version=None):
        if style not in ('original','original-repair','gatehold','vtol'):raise ValueError('Unknown style')
        if action=='scan':
            self.player.scan()
            return
        if action=='host' or (action=='join' and not self.enabled):policy.busy(True)
        if action=='join':
            if self.stopping or self.enabled or self.rooms or not self.player.start(key,style):
                raise BlockingIOError()
            self.revision=os.urandom(12).hex()
            return
        if action=='leave':
            if not self.player.proc:raise BlockingIOError()
            self.player.stop()
            self.revision=os.urandom(12).hex()
            return
        if self.player.proc:raise BlockingIOError()
        if self.stopping or action not in ('host', 'stop', 'kill') or key not in MODES:
            raise ValueError('Invalid request')
        enabled = action == 'host'
        if not enabled:
            key = self.key
        if enabled and key=='rbot':
            selected = self.bot_version if bot_version is None else bot_version
            if not bot_versions.exists(selected, VERSION_STORE):raise ValueError('Unknown bot version')
            if self.rooms and (style!=self.style or selected!=self.bot_version):raise BlockingIOError()
            version_tmp = self.version_file.with_suffix('.next')
            version_tmp.write_text(selected)
            version_tmp.replace(self.version_file)
            self.bot_version = selected
            tmp=self.style_file.with_suffix('.next')
            tmp.write_text(style)
            tmp.replace(self.style_file)
            self.style=style
        if self.cycle.phase:self.cycle.cancel()
        self.history.select(key, enabled)
        self.key, self.enabled = key, enabled
        for r in self.rooms.values():
            if action == 'kill':
                r.reason = 'Killed'
                r.stop_at = time.monotonic()
                r.proc.kill()
            elif r.phase != 'playing' and (not enabled or r.key != key):
                r.reason = 'Switched' if enabled else 'Stopped'
                r.stop()
        self.revision = os.urandom(12).hex()
        self.tick()

    def dashboard(self, page=0):
        return dict(self.history.page(page), evaluation=self.cycle.phase, movement=motion.summary(), style=self.style, botVersion=self.bot_version, versions=bot_versions.catalog(VERSION_STORE), player=self.player.snapshot(), enabled=self.enabled, selected=self.key,
                    version=self.revision, retry=self.retry if time.time()<self.retry else None,
                    rooms=[dict(port=r.port, key=r.key, botVersion=r.bot_version, phase='closing' if r.stop_at else
                                'loading' if r.phase=='playing' and not r.started else r.phase,
                                players=r.players, ready=r.ready, spectators=r.spectators,
                                registered=bool(r.lobby)) for r in self.rooms.values()])

    def defer(self, seconds):
        self.retry = max(self.retry, time.time() + seconds)
        tmp = self.delay.with_suffix('.tmp')
        tmp.write_text(str(self.retry))
        tmp.replace(self.delay)

    def reconcile(self):
        if self.player.proc or self.stopping or not self.enabled or time.time() < self.retry:
            return
        # Count even a stopping process until wait() confirms it has exited.
        if len(self.rooms) >= 2 or any(r.phase != 'playing' for r in self.rooms.values()):
            return
        port = next(p for p in PORTS if p not in self.rooms)
        try:
            version = self.bot_version if self.key == 'rbot' else ''
            self.rooms[port] = Room(port, launch(port, self.events, self.key, self.style, version), self.key, version)
        except OSError as exc:
            print('Launch failed', exc)
            self.defer(60)

    def report(self, r, line):
        # Final Warzone 4.7 story log. Never persist raw reports or identities.
        if r.phase != 'playing' or not line.endswith('__ENDREPORTextended__'):
            return
        try:
            report = json.loads(line[len('__REPORTextended__'):-len('__ENDREPORTextended__')])
            game = report['game']
            players = sorted(report['playerData'], key=lambda x:x['index'])
            count = MODES[r.key][4]
            if (not report.get('endDate') or game['mapName'] != MODES[r.key][1]
                    or [x['index'] for x in players] != list(range(count))):
                return
            names = [x['name'].strip().encode('utf-8','ignore')[:64].decode('utf-8','ignore')
                     for x in players]
            if not all(names):
                return
            if r.key == 'rbot':
                if getattr(r.proc,'paired',False):
                    if not r.proc.loaded or names[0]!='RBot' or any(x.get('ai') for x in players):return
                elif (players[0].get('ai') or {}).get('scriptName') != 'rbot3.js' or players[1].get('ai'):
                    return
                names[0] = 'RBot'
            winners = [x for x in players if x.get('usertype')=='winner']
            valid = (not game.get('timeout') and not game.get('cheated')
                     and all(x.get('usertype') in ('winner','loser') for x in players)
                     and (len(winners)==1 if r.key in ('rb','rbot') else
                          len(winners)==3 and len({x['team'] for x in winners})==1))
            mask = sum(1<<x['index'] for x in winners) if valid else 0
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
            return
        r.started = r.started or int(time.time())
        r.finished = time.monotonic()
        self.history.record(r)
        self.history.result(r, names, mask)
        if r.key=="rbot":rbarchive.capture(self.history.db,r.lobby,report)

    def handle(self, proc, line):
        r = next((r for r in self.rooms.values() if r.proc is proc), None)
        if not r:
            return
        if line is None:
            r.close_commands()
            self.history.close(r)
            if r.key == "rbot" and r.started:
                self.history.publish(self.public_file)
                try: (rbarchive.ROOT/"refresh").touch()
                except OSError: print("Archive refresh deferred")
            del self.rooms[r.port]
            if not self.stopping and r.stop_at is None and (r.phase != 'playing' or proc.returncode):
                self.defer(30)
            return
        if r.stop_at is not None:
            return
        if line.startswith('__REPORTextended__'):
            self.report(r,line)
            return
        if line.startswith(('WZEVENT: lobbyerror', 'WZEVENT: lobbysocketerror')):
            limited = 'RATE_LIMITED' in line or '429' in line
            code = re.search(r'lobbyerror \(([A-Za-z0-9_-]+)\)', line)
            print(r.port, 'Lobby error', code[1] if code else 'transport',
                  'Backing off', 'rate limit' if limited else 'registration')
            self.defer(900 if limited else 300)
            if r.phase != 'playing':
                r.stop()
        elif line.startswith('WZEVENT: player join: ') and r.phase != 'playing':
            self.cycle.reset()
            fields = line.split()
            if len(fields) >= 6 and re.fullmatch('[0-9a-fA-F]{64}', fields[5]):
                identity = fields[5]
                if identity not in r.welcomed and not r.finished and not self.stopping:
                    r.send(welcome_commands(identity, r.key))
                    r.welcomed.add(identity)
        elif line.startswith('WZEVENT: playerLeft: '):
            for token in line.split():
                r.welcomed.discard(token)
        elif line.startswith('WZEVENT: lobbyid:') and not r.lobby:
            r.lobby = line.split(':', 2)[2].strip()
        elif line == 'WZEVENT: startMultiplayerGame':
            r.phase = 'playing'
        elif line == 'WZCMD: stdinReadReady':
            r.next_poll = time.monotonic() + 1
        elif line.startswith('__WZROOMSTATUS__'):
            match = re.match(r'__WZROOMSTATUS__(.*?)__ENDWZROOMSTATUS__', line)
            if not match:
                return
            try:
                status = json.loads(match[1])
            except ValueError:
                return
            data = status.get('data', {})
            state = data.get('state')
            now = time.monotonic()
            if data.get('lobbyid') and not r.lobby:
                r.lobby = str(data['lobbyid'])
            if state == 'lobby' and r.phase != 'playing':
                if data.get('map') and data['map'] != MODES[r.key][1]:
                    print('Wrong map, stopping')
                    self.defer(900)
                    r.stop()
                    return
                r.phase = 'waiting'
            elif state in ('starting','started'):
                if state == 'started' and not r.started:
                    r.started = int(time.time())
                r.phase = 'playing'
            elif state == 'ended':
                r.finished = r.finished or now
            players = status.get('players')
            if getattr(proc,'paired',False) and isinstance(players,list) and len(players)==2:
                # Only normalize the managed local seat in the manager's copy.
                # The game, replay and network retain two real player slots.
                first=players[0]
                if first.get('type') in ('player','human') and first.get('name')=='RBot':
                    if not proc.seat_ok:print('Sweep seat verified: RBot player 0',r.port)
                    proc.seat_ok=True
                    players[0]=dict(first,type='bot')
                elif state=='lobby' and (first.get('type')!='open' or proc.seat_ok):
                    r.reason='Local seat unavailable'
                    self.defer(60)
                    r.stop()
                    return
            if isinstance(players, list) and len(players) == MODES[r.key][4]:
                if state in ('starting','started') and not r.logged_start:
                    names = [x['name'].strip().encode('utf-8', 'ignore')[:64].decode('utf-8','ignore')
                             for x in players if x.get('type') in ('player','human')
                             and not x.get('host') and isinstance(x.get('name'), str)]
                    if len(names) >= len(r.names):
                        r.names = [name for name in names if name]
                        if r.key == 'rbot' and r.names:
                            r.names.insert(0, 'RBot')
                r.ready = sum(bool(x.get('ready')) for x in players if x.get('type') in ('player','human'))
                r.spectators = sum(x.get('type') == 'spec' and not x.get('host')
                                   for x in status.get('specs', []))
                r.players = sum(x.get('type') in ('player', 'human') and
                                x.get('status') not in ('left', 'disconnected', 'dropped')
                                for x in players)
                if state == 'started' and not r.players:
                    r.empty = r.empty or now
                    if now - r.empty >= 90:
                        r.stop()
                else:
                    r.empty = None
            self.cycle.observe(self,r,status,now)

        self.history.record(r)

    def tick(self):
        now = time.monotonic()
        if self.stopping:self.player.stop()
        self.player.tick(now)
        for r in self.rooms.values():
            if self.stopping:
                r.stop()
            elif r.phase != 'playing' and not r.stop_at and not r.lobby and now-r.created > 150:
                print(r.port, 'No lobby ID after 150s')
                self.defer(300)
                r.stop()
            if getattr(r.proc,'paired',False) and not r.stop_at and not r.finished:
                c=r.proc.client
                if r.phase!='playing' and ((c and c.poll() is not None) or
                                           (not r.proc.seat_ok and now-r.created>35)):
                    print('Sweep connection lost, closing lobby')
                    self.defer(90)
                    r.stop()
                elif r.phase=='playing' and c and c.poll() is not None:
                    r.client_exit=getattr(r,'client_exit',now)
                    if now-r.client_exit>90:r.stop()
            r.tick(now)
        for port in PORTS:
            if port not in self.rooms and now >= self.next_prune[port]:
                prune(ROOT / str(port))
                prune(profile_dir(port,"rbot"))
                self.next_prune[port] = now + 86400
        if not self.cycle.wait(self,now):
            policy.busy(bool(self.enabled or self.rooms or self.player.proc or self.stopping))
            self.reconcile()
        state = dict(rooms={r.port: dict(phase='closing' if r.stop_at else r.phase,
                                         lobby=r.lobby, players=r.players, pid=r.proc.pid)
                            for r in self.rooms.values()},
                     retry_after=self.retry if self.retry > time.time() else None)
        topology = tuple((port,r.proc.pid,r.phase,bool(r.stop_at)) for port,r in self.rooms.items())
        topology=(topology,bool(self.player.proc))
        if topology != getattr(self, 'topology', None):
            self.topology = topology
            self.revision = os.urandom(12).hex()
        if state != self.last:
            value = json.dumps(state)
            print(value)
            tmp = ROOT / 'status.tmp'
            tmp.write_text(value + '\n')
            tmp.replace(ROOT / 'status.json')
            self.last = state

    def run(self):
        def stop(*_):
            self.stopping = True
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, stop)
        while not self.stopping or self.rooms or self.player.proc:
            self.tick()
            try:
                event = self.events.get(timeout=1)
            except queue.Empty:
                continue
            if isinstance(event, tuple):
                self.handle(*event)
            else:
                event.dispatch(self)


if __name__ == '__main__':
    with (ROOT / 'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        mode_lock=Path('/opt/rbot-player47/mode.lock').open('rb')
        fcntl.flock(mode_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        policy.busy(True)
        (policy.ROOT/'ticket.json').unlink(missing_ok=True)
        prepare()
        from panel_server import serve
        pool = Pool(Path("/run/opa-3v3/results.json"))
        serve(pool.events)
        try:
            pool.run()
        finally:
            pool.history.db.close()

