"""Bounded movement-only learner. No code from match reports is evaluated."""
from pathlib import Path
from collections import deque,defaultdict
import json,hashlib,re,time,threading,statistics,logging
import policy, five_policy as five
APP=Path('/opt/opa-3v3/movement-0814bb73')
FILES={'original':('original-motion.js','original-engine','9c4e240d70130bee60a90c712a53d8751a6d6e49614beb5d54434e212a6a4bc8'),
       'original-repair':('movement-rbot.js','engine','0814bb736ac8854b477a2d43551575310ad26714f73277472214abe4d0977b8c')}
FILES[five.STYLE]=(str(five.APP/"controller.js"),str(five.APP/"engine"),five.DIGEST)
LOCK=threading.RLock()
DEFAULT='400000'
def digit(s):
 if type(s)!=str or not re.fullmatch('[0-4]{6}',s):raise ValueError('bad motion table')
 return s
def code(style,table):
 if style==five.STYLE:return five.code(table)
 name,_,digest=FILES[style]
 src=(APP/name).read_bytes()
 marker=b'"table": [4, 0, 0, 0, 0, 0]'
 if hashlib.sha256(src).hexdigest()!=digest or src.count(marker)!=1:raise ValueError('movement base mismatch')
 return src.replace(marker,b'"table": '+json.dumps(list(map(int,digit(table)))).encode())
def path(style):
 assert style in FILES
 if style==five.STYLE:return policy.ROOT/'motion-counter-e592af.json'
 return policy.ROOT/('motion-'+style+'.json')
def state(style):
 f=path(style)
 if f.exists():
  d=json.loads(f.read_bytes());(five.validate if style==five.STYLE else digit)(d['champ']);return d
 return dict(champ=five.DEFAULT if style==five.STYLE else DEFAULT,games=0,learned=0,stats={},seen=[],recent=[],queue=[],trial=None,previous=None,blocked=[],last='Ready',updated=0)
def save(style,d):
 data=json.dumps(d,allow_nan=False,separators=(',',':'))
 if len(data)>65536:raise ValueError('movement cap')
 policy.save(path(style).name,d)
def summary():
 out={}
 for style in FILES:
  try:
   d=state(style);t=d['trial']
   out[style]=dict(games=d['games'],learned=d['learned'],sample=d.get('sample'),queued=len(d['queue']),last=d['last'],played=len(t['scores']) if t else 0,testing=bool(t))
  except Exception:out[style]=dict(last='State unavailable')
 return out
def propose(d,contexts):
 # Contextual bandit. Compare the incumbent with alternatives using offline
 # priors, recent returns, and an exploration bonus only in private matches.
 prior=json.loads((APP/'model-12.json').read_bytes())['details']
 options=[]
 for k in contexts:
  cur=int(d['champ'][k])
  for a in range(5):
   if a==cur:continue
   trial=d['champ'][:k]+str(a)+d['champ'][k+1:]
   if trial in d['blocked'] or trial in d['queue'] or (d['trial'] or {}).get('candidate')==trial:continue
   def score(j):
    n,total=d['stats'].get(str(k)+str(j),[0,0])
    return (total+prior[k][j]['score']*3)/(n+3)
   attempts=d.setdefault('tries',{}).get(trial,0)
   options.append((score(a)-score(cur)+.12/(attempts+1)**.5,trial))
 if options:
  trial=max(options)[1]
  d['queue']=(d['queue']+[trial])[-24:]
  d['tries'][trial]=d['tries'].get(trial,0)+1
  if len(d['tries'])>90:d['tries'].pop(next(iter(d['tries'])))
def ingest(style,table,key,win,frames,joining=False,timeout=False):
 with LOCK:
  d=state(style)
  if key in d['seen']:return
  d['seen']=(d['seen']+[key])[-128:];d['games']+=1
  if style==five.STYLE:
   five.update(d,table,win,frames,joining,timeout)
   save(style,d)
   print("Movement5",d["games"],d["sample"],"queued",len(d["queue"]),flush=True)
   return
  obs=defaultdict(list)
  for k,a,n,kills,lost,advance in frames:
   if int(table[k])!=a:continue
   reward=max(-1,min(1,(kills-lost)/max(n,8)))+.012*max(-10,min(10,advance))
   obs[k,a].append(reward)
  for (k,a),v in obs.items():
   idx=str(k)+str(a);n,total=d['stats'].get(idx,[0,0])
   d['stats'][idx]=[.96*n+1,.96*total+statistics.mean(v)]
  if obs:d['learned']+=1
  if table==d['champ']:
   w=d['recent']=(d['recent']+[int(win)])[-5:]
   if d['previous'] and (w[-3:]==[0,0,0] or len(w)==5 and sum(w)<=1):
    d['blocked']=(d['blocked']+[table])[-12:]
    d.update(champ=d['previous'],previous=None,trial=None,queue=[],recent=[],last='Rolled back')
   elif obs:propose(d,sorted({k for k,a in obs}))
  save(style,d)
  print('Movement',style,'game',d['games'],'windows',len(frames),'queue',len(d['queue']),flush=True)
class Learner:
 def __init__(self,style,joining=False):
  self.style=style;self.table=state(style)['champ']
  self.seat=None if joining else 0
  self.joining=joining;self.frames=deque(maxlen=512);self.done=False
 def feed(self,line):
  if self.done:return
  try:
   if self.seat is None:
    slot=re.search(r'\[loadMultiScripts:\d+\] RBot loaded in multiplayer slot ([01])\s*$',line)
    if slot:self.seat=int(slot[1])
   if self.style==five.STYLE:
    five.observe(line,self.frames)
   elif line.startswith('MOUT ') and len(line)<150:
    t,k,a,n,h,l,delta,o=map(int,line.split()[1:])
    if 0<=k<6 and 0<=a<5 and 4<=n<=250 and 0<=h<=250 and 0<=l<=250 and abs(delta)<=512:
     self.frames.append((k,a,n,h,l,delta))
   prefix=('RBEND ' if self.joining else '')+'__REPORTextended__'
   if self.seat is None or not line.startswith(prefix):return
   r,idx=json.JSONDecoder().raw_decode(line[len(prefix):])
   if line[len(prefix)+idx:].strip()!='__ENDREPORTextended__':return
   g=r['game'];h=g['mapHash']
   if g['maxPlayers']!=2 or g.get('cheated') or not re.fullmatch('[a-fA-F0-9]{64}',h):return
   players={p['index']:p for p in r['playerData']}
   p,b=players[self.seat],players[1-self.seat]
   if not g['timeout'] and sorted([p['usertype'],b['usertype']])!=['loser','winner']:return
   key=hashlib.sha256(str((g['startDate'],h,self.seat,self.joining)).encode()).hexdigest()
   ingest(self.style,self.table,key,p['usertype']=='winner' and not g['timeout'],self.frames,self.joining,g['timeout'])
   self.done=True
  except Exception:logging.exception('Movement sample rejected')
