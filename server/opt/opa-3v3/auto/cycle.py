"""Pause only a continuously empty experimental RBot room for one private round."""
import time,os,logging
import policy,worker
EMPTY_SECONDS=300
def vacant(status):
 players=status.get('players')
 specs=status.get('specs')
 return (isinstance(players,list) and len(players)==2
         and sorted(x.get('type','') for x in players)==['bot','open']
         and isinstance(specs,list) and all(x.get('type')=='open' or x.get('host') for x in specs))
class Cycle:
 def __init__(self):
  self.phase=None
  self.reset()
 def reset(self):
  self.room=None;self.last=None;self.since=None;self.confirm=False
 def cancel(self):
  self.phase=None;self.reset()
  (policy.ROOT/'ticket.json').unlink(missing_ok=True)
 def eligible(self,p):
  return p.enabled and p.key=='rbot' and p.style in ('original','original-repair') and not p.player.proc and not p.stopping
 def observe(self,p,r,status,now):
  if self.phase:return
  if not (self.eligible(p) and len(p.rooms)==1 and r.key=='rbot' and r.phase=='waiting'
          and r.lobby and not r.stop_at and status.get('data',{}).get('state')=='lobby'
          and vacant(status) and not r.players and not r.spectators and p.events.empty()):
   self.reset();return
  if self.room is not r or now-self.last>12:
   self.room=r;self.since=now;self.confirm=False
  self.last=now
  if now-self.since<EMPTY_SECONDS:return
  if not self.confirm:
   self.confirm=True;r.send('status');return
  try:
   if not worker.pending() or not worker.headroom():
    self.since=now-EMPTY_SECONDS+60;self.confirm=False;return
  except Exception:
   logging.exception("Skipping RBot pause");self.reset();return
  self.phase='closing';r.reason='Private test';r.stop()
  print('Empty RBot lobby yielding for one evaluation')
 def wait(self,p,now):
  if not self.phase:return False
  if not self.eligible(p):
   self.cancel();return False
  if p.rooms:return True
  ticket=policy.ROOT/'ticket.json'
  if self.phase=='closing':
   try:
    self.token=os.urandom(12).hex()
    policy.save('ticket.json',dict(token=self.token))
    self.started=now;self.phase='testing'
    policy.busy(False)
    (policy.ROOT/'wake').touch()
    return True
   except OSError:logging.exception("Unable to wake evaluator")
  elif ticket.exists():
   data=policy.read('ticket.json',{})
   if data.get('token')==self.token and now-self.started<(740 if data.get('running') else 30):
    return True
  self.cancel()
  print('Private window closed, resuming RBot hosting')
  return False
