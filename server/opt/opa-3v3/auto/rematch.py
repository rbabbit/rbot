"""Rematches use public player hashes, shared by the two hosts and the joining client."""
import json,logging,re,secrets,threading
import banter,motion,policy

_lock=threading.Lock()
_plan=re.compile(r'RBPLAN ([01]) ([GCB]) ([0-9a-f]{64}|-)')
_record=re.compile(r'([0-9a-f]{64}) ([GCB][0-3][0-2])')

def update(key,used,won):
    with _lock:
        path=policy.ROOT/'rematches.db'
        rows={}
        if path.exists():
            if path.stat().st_size>8192*69:raise ValueError('rematch file too large')
            for line in path.read_text('ascii').splitlines():
                m=_record.fullmatch(line)
                if m:rows[m[1]]=m[2]
        previous=rows.pop(key,'G00')
        if previous[0]!=used:return  # Another slot already changed the plan.
        streak=int(previous[1])+1 if won else 0
        misses=0 if won else int(previous[2])+1
        plan=used
        if not won or streak>=4:
            if misses>=3:
                plan='G'
                misses=0
            elif used=='G':
                plan=secrets.choice(('C','B'))
            else:
                plan='B' if used=='C' else 'C'
            streak=0
        rows[key]=f'{plan}{streak}{misses}'
        temp=path.with_suffix('.next')
        temp.write_text(''.join(f'{k} {v}\n' for k,v in list(rows.items())[-8192:]),encoding='ascii')
        temp.chmod(0o600)
        temp.replace(path)
        logging.info('Rematch plan %s -> %s',used,plan)

class Rematch:
    style='original-repair'
    def __init__(self,joining=False):
        self.motion=motion.Learner(self.style,joining)
        self.table=self.motion.table
        self.joining=joining
        self.plan=None
        self.done=False

    def feed(self,line):
        if self.done:return
        try:
            if not self.plan:
                m=_plan.fullmatch(line.rstrip())
                if not m:return
                self.seat=int(m[1])
                if not self.joining and self.seat!=0:return
                self.plan=m[2]
                self.key=m[3]
                self.motion.seat=self.seat
                return
            if self.plan!='G':self.motion.feed(line)
            prefix=('RBEND ' if self.joining else '')+'__REPORTextended__'
            if self.key=='-' or not line.startswith(prefix):return
            r,i=json.JSONDecoder().raw_decode(line[len(prefix):])
            if line[len(prefix)+i:].strip()!='__ENDREPORTextended__':return
            g=r['game']
            if not r.get('endDate') or g['maxPlayers']!=2 or g.get('cheated') or g.get('timeout'):return
            players={p['index']:p for p in r['playerData']}
            if set(players)!={0,1} or any(p.get('ai') for p in players.values()):return
            us,them=players[self.seat],players[1-self.seat]
            if sorted([us['usertype'],them['usertype']])!=['loser','winner']:return
            if them.get('publicKey') and banter.playerid(them['publicKey'])!=self.key:return
            update(self.key,self.plan,us['usertype']=='winner')
            self.done=True
        except Exception:
            logging.exception('Rematch result skipped')

