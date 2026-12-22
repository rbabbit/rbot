"""Bounded public-ID history. Neither names nor private keys are stored."""
import base64,hashlib,json,os,re,secrets,threading,logging
from pathlib import Path
DB=Path('/var/lib/rblab/banter.db')
LIMIT=18000 # 127 bytes/row including newline, even both files together <5 MB.
LOCK=threading.Lock()
ID=re.compile('[0-9a-f]{64}')
DATA=re.compile('[RWL](?:[0-9a-f]{2}){0,30}')
def records():
    if not DB.exists():return {}
    if DB.stat().st_size>LIMIT*127:raise ValueError('oversized history')
    return {a:b for a,b in (l.split() for l in DB.read_text('ascii').splitlines()) if ID.fullmatch(a) and DATA.fullmatch(b)}
def save(key,*,msg=None,outcome=None):
    if not key or not ID.fullmatch(key):return
    with LOCK:
        rows=records()
        old=rows.pop(key,'R')
        if msg is not None:
            if not re.fullmatch('[0-9a-f]{2}',msg) or int(msg,16)>=156:return
            new=old[0]+(old[1:]+msg)[-60:]
        elif outcome in ('W','L'):new=outcome+old[1:]
        else:return
        while len(rows)>=LIMIT:del rows[next(iter(rows))]
        rows[key]=new
        tmp=DB.with_suffix('.new')
        with tmp.open('w',encoding='ascii') as f:
            os.fchmod(f.fileno(),0o600)
            for k,v in rows.items():f.write(k+' '+v+'\n')
            f.flush();os.fsync(f.fileno())
        tmp.replace(DB)
def playerid(pk):
    b=base64.b64decode(pk,validate=True)
    return hashlib.sha256(b).hexdigest() if len(b)==32 else None
class Session:
    def __init__(self,home=None):
        self.script=home/'multiplay/skirmish/rbot3.js' if home else None
        self.code=self.script.read_bytes() if home else None
        self.key=None
        self.locked=False
        self.sent=set()
        self.start=False
        self.seat=0 if home else None
        self.done=False
    def select(self,key):
        if self.locked or key==self.key:return
        if self.script:
            with LOCK:value=records().get(key,'N')
            data=self.code.replace(b'RBCHATMEM',value.encode()).replace(b'RBCHATSEED',str(secrets.randbits(32)).encode())
            tmp=self.script.with_suffix('.chat')
            tmp.write_bytes(data);tmp.replace(self.script)
        self.key=key
    def feed(self,line):
        if self.done:return
        try:self.handle(line.rstrip())
        except Exception:logging.warning('Skipped chat memory update')
    def handle(self,s):
        if not self.locked:
            if self.script:
                if s.startswith('WZEVENT: player join: 1 '):
                    fields=s.split()
                    key=playerid(fields[4])
                    self.select(key if key and key==fields[5].lower() else None)
                elif s.startswith('WZEVENT: playerLeft: 1 '):self.select(None)
                elif s.startswith('__WZROOMSTATUS__'):
                    status=json.JSONDecoder().raw_decode(s[len('__WZROOMSTATUS__'):])[0]
                    if status['data']['state']=='lobby':
                        people=[p for p in status['players'] if p['type'] in ('player','human') and not p.get('host')]
                        self.select(playerid(people[0]['pk']) if len(people)==1 and people[0].get('pk') else None)
                elif s=='WZEVENT: startMultiplayerGame':self.locked=True
            else:
                if s.startswith('RBCHATID ') and ID.fullmatch(s[9:]):self.select(s[9:])
                seat=re.search(r'\[loadMultiScripts:\d+\] RBot loaded in multiplayer slot ([01])$',s)
                if seat:self.seat=int(seat[1]);self.locked=True
        if not self.key:return
        if s.startswith('RBSAID ') and len(s)==9 and s[7:] not in self.sent and len(self.sent)<4:
            self.locked=True
            save(self.key,msg=s[7:]);self.sent.add(s[7:])
        prefix=('' if self.script else 'RBEND ')+'__REPORTextended__'
        if self.seat is None or not s.startswith(prefix):return
        r,idx=json.JSONDecoder().raw_decode(s[len(prefix):])
        if s[len(prefix)+idx:].strip()!='__ENDREPORTextended__':return
        g=r['game']
        if g['maxPlayers']!=2 or g.get('cheated') or g.get('timeout'):return
        players={p['index']:p for p in r['playerData']}
        p,b=players[self.seat],players[1-self.seat]
        if sorted([p['usertype'],b['usertype']])!=['loser','winner']:return
        if b.get('publicKey') and playerid(b['publicKey'])!=self.key:return
        save(self.key,outcome='W' if p['usertype']=='winner' else 'L')
        self.done=True
