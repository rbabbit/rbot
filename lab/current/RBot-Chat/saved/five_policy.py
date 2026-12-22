"""Bounded live movement controller. Accept only bits at known script offsets."""
import hashlib,json,re,statistics,time
from pathlib import Path
from collections import defaultdict
APP=Path('/opt/opa-3v3/reserve-01f72345')
STYLE='original-repair'
PRIOR=json.loads((APP/'prior.json').read_bytes())
KEYS=PRIOR['keys']
DEFAULT=PRIOR['bits']
SOURCE=(APP/'controller.js').read_bytes()
DIGEST='01f723452225b54a030ee8d094737c1158208755cfe4add5bda8bb68672d99dd'
if hashlib.sha256(SOURCE).hexdigest()!=DIGEST:raise ValueError('invalid controller')
def validate(bits):
 if not isinstance(bits,str) or not re.fullmatch('[01]{27}',bits):raise ValueError('bad movement policy')
 return bits
def code(bits):
 data=bytearray(SOURCE)
 for k,a,b in zip(KEYS,DEFAULT,validate(bits)):
  match=('"'+k+'": '+a).encode()
  if SOURCE.count(match)!=1:raise ValueError(k)
  data[SOURCE.index(match)+len(match)-1]=ord(b)
 return bytes(data)
def observe(line,frames):
 if not line.startswith('MOVE5 ') or len(line)>180:return
 fields=line.split()
 if len(fields)!=11:return
 _,t,area,key,act,n,k,l,adv,hp,breach=fields
 if key not in KEYS or area!=key.split('.')[0] or act not in ('0','1'):return
 try:t,n,k,l,adv,hp,breach=map(int,(t,n,k,l,adv,hp,breach))
 except ValueError:return
 if not (0<t<86400000 and 0<n<=12000 and 0<=k<=300 and 0<=l<=300 and abs(adv)<=512 and abs(hp)<=50000 and abs(breach)<=300):return
 safety=min(0,hp)/400+breach/12
 value=(k-l)/max(6,k+l)+(.7 if area in ('flank','timing') else .12)*adv/10+(.4 if area!='defence' else 1)*safety
 frames.append((KEYS.index(key),act,max(-2,min(2,value))))
def propose(d,contexts):
 options=[]
 for i in contexts:
  cur=int(d['champ'][i])
  trial=d['champ'][:i]+str(1-cur)+d['champ'][i+1:]
  if trial in d['blocked'] or trial in d['queue'] or trial==(d['trial'] or {}).get('candidate'):continue
  def score(a):
   prior,total,_=PRIOR['scores'].get(KEYS[i],[[0,0,0],[0,0,0]])[a]
   n,s=d['stats'].get(KEYS[i]+str(a),[0,0])
   return (s+min(3,prior)*total/max(1,prior))/(n+min(3,prior)+1)
  attempts=d.setdefault('tries',{}).get(trial,0)
  options.append((score(1-cur)-score(cur)+.18/(1+attempts)**.5,trial))
 if not options:return
 trial=max(options)[1]
 d['queue'].append(trial)
 d['tries'][trial]=d['tries'].get(trial,0)+1
 if len(d['tries'])>60:d['tries'].pop(next(iter(d['tries'])))
def update(d,table,win,frames,joining,timeout):
 obs=defaultdict(list)
 for i,a,v in frames:
  if table[i]==a:obs[i].append(v)
 result=-.6 if timeout else 1 if win else -1
 for i,v in obs.items():
  key=KEYS[i]+table[i]
  n,s=d['stats'].get(key,[0,0])
  d['stats'][key]=[.96*n+1,.96*s+statistics.mean(v)+.55*result]
 if obs:d['learned']+=1
 areas=sorted({KEYS[i].split('.')[0] for i in obs})
 d['sample']=dict(mode='join' if joining else 'host',areas=areas,windows=sum(map(len,obs.values())),time=int(time.time()))
 if table!=d['champ']:return
 w=d['recent']=(d['recent']+[int(win)])[-5:]
 if d['previous'] and (w[-3:]==[0,0,0] or len(w)==5 and sum(w)<=1):
  d['blocked']=(d['blocked']+[table])[-12:]
  d.update(champ=d['previous'],previous=None,trial=None,queue=[],recent=[],last='Rolled back')
 elif obs:
  propose(d,sorted(obs))
  if d['queue']:d['last']='Awaiting private test'
 else:d['last']='No eligible movements'
