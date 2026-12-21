"""Local, bounded post-match training. No access to write the active model."""
import storage_guard,policy
import hashlib,json,math,random,re,sqlite3
from pathlib import Path
from collections import deque
DB=Path('/var/lib/opa-3v3/rbot-training.sqlite3')
SCRIPT=Path(policy.__file__).with_name('aggressive.js')
RO='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
CHAMP=policy.digest(policy.BASE)
def sha(b):return hashlib.sha256(b).hexdigest()
def train(db,r):
 # Online logistic regression. One gradient averaged across all snapshots per match.
 key=r['map']+':'+r['model']
 if not storage_guard.space(db):raise OSError('low disk space')
 if not Path(db).exists():storage_guard.install(db)
 with sqlite3.connect(db,timeout=3) as c:
  storage_guard.bound(c)
  c.execute('CREATE TABLE IF NOT EXISTS games(id TEXT PRIMARY KEY,data TEXT NOT NULL)')
  c.execute('CREATE TABLE IF NOT EXISTS models(k TEXT PRIMARY KEY,data TEXT NOT NULL)')
  if not c.execute('INSERT OR IGNORE INTO games VALUES (?,?)',(r['id'],json.dumps(r))).rowcount:return False
  old=c.execute('SELECT data FROM models WHERE k=?',(key,)).fetchone()
  state=json.loads(old[0]) if old else dict(n=0,w=[0.]*16,contexts={})
  weights=state['w']; credit={}; grad=[0.]*len(weights)
  frames=r['frames'] or [[0,-1,0,0,0,0,0,0,0,0,0]]
  y=r['win']
  last=[0]*4
  for t,m,a,b,d,k,l,*orders in frames:
   x=[1,r['seat'],min(t/1800000,1),a/150,b/150,d/120,(k-l)/(1+k+l)]+[int(m==i) for i in range(5)]+[v/(1+sum(orders)) for v in orders]
   score=sum(w*z for w,z in zip(weights,x))
   err=y-1/(1+math.exp(-max(-30,min(score,30))))
   # Credit each action in proportion to its use since the previous sample.
   prev=last
   counts=[max(0,v-u) for v,u in zip(orders,prev)]
   last=orders
   acc=credit.setdefault(m,[0.,0.,0.,0.])
   for j,v in enumerate(counts):acc[j]+=err*v/max(1,sum(counts))
   for i,z in enumerate(x):grad[i]+=err*z/len(frames)
  state['w']=[.999*w+.18*g for w,g in zip(weights,grad)]
  state['n']+=1
  # Learn a separate expected reward for each observed contact and starting side.
  # Generate an offline challenger only for decisions actually used by this actor.
  net=json.loads(json.dumps(r['net']))
  for m in sorted(set(f[1] for f in frames)):
   stat=state['contexts'].setdefault(str((r['seat'],m)),[0,0.,0])
   stat[0]+=1;stat[1]+=(r['utility']-stat[1])/stat[0];stat[2]+=y
   if m<0 or not net[m] or (r['seat']==0 and m in (0,1)):continue
   # Mode 4 has separate 30-weight banks for north and south.
   offset=30 if m==4 and len(net[m])==60 and r['seat']==1 else 0
   rng=random.Random(r['id']+str(m))
   sigma=.05+.3*(1-(stat[2]+1)/(stat[0]+2))
   for j,s in enumerate([.85,.7,.8,.8,.6,.31,1.7,.65,.8,1.3,4,3,195,18,1.3,1.3,.52]):
    net[m][offset+j]=round(net[m][offset+j]+rng.gauss(0,sigma*s),4)
   # Positive retreat credit raises risk bias. Attack credit lowers
   # the direct-fire threshold. Move credit increases forward depth.
   key2=str((r['seat'],m))
   avg=state.setdefault('advantages',{}).setdefault(key2,[0.]*4)
   for j,val in enumerate(credit[m]):avg[j]=.85*avg[j]+.15*val/len(frames)
   for j,delta in [(0,avg[0]),(9,-avg[1]),(10,avg[2]*3)]:
    net[m][offset+j]=round(net[m][offset+j]+delta,4)
   for j,lo,hi in [(5,0,1),(6,2,8),(12,300,1070),(13,55,127),(16,.4,2)]:
    net[m][offset+j]=min(hi,max(lo,net[m][offset+j]))
  # Even when no neural bank fired, a flamer screen can teach the siege response.
  if any(f[1]==3 for f in frames):
   if len(net)==5:net.append([96,11])
   rng=random.Random(r['id']+'siege')
   net[5][0]=max(80,min(116,net[5][0]+rng.choice([-4,4])*(2-y)))
   net[5][1]=max(8,min(14,net[5][1]+rng.choice([-1,1])))
  if net!=r['net']:
   policy.render(net)
   state['proposal']=net
   state['sequence']=state['n']
  c.execute('INSERT OR REPLACE INTO models VALUES (?,?)',(key,json.dumps(state)))
  for table,limit in [('games',256),('models',32)]:
   c.execute(f'DELETE FROM {table} WHERE rowid NOT IN (SELECT rowid FROM {table} ORDER BY rowid DESC LIMIT ?)',(limit,))
 return True
class Learner:
 def __init__(self,joining=False,db=DB):
  self.script=policy.selected()
  self.seat=None if joining else 0
  self.joining=joining;self.db=db;self.frames=deque(maxlen=180);self.done=False
 def feed(self,line):
  if self.done:return
  try:
   if self.joining and self.seat is None:
    slot=re.search(r'\[loadMultiScripts:\d+\] RBot loaded in multiplayer slot ([01])\s*$',line)
    if slot:self.seat=int(slot[1])
   if line.startswith('XP ') and len(line)<200:
    f=list(map(int,line.split()[1:]))
    if len(f)==11 and 0<=f[1]<5 and all(abs(x)<100000000 for x in f):self.frames.append(f)
   prefix=('RBEND ' if self.joining else '')+'__REPORTextended__'
   if self.seat is None or not line.startswith(prefix):return
   r,idx=json.JSONDecoder().raw_decode(line[len(prefix):])
   if line[len(prefix)+idx:].strip()!='__ENDREPORTextended__':return
   g=r['game'];h=g['mapHash']
   if g['maxPlayers']!=2 or g.get('cheated') or not re.fullmatch('[a-fA-F0-9]{64}',h):return
   players={p['index']:p for p in r['playerData']}
   p,b=players[self.seat],players[1-self.seat]
   if not g['timeout'] and p['usertype'] not in ('winner','loser'):return
   script=self.script;model=sha(script)

   net=json.JSONDecoder().raw_decode(script.decode().split('const net=',1)[1])[0]
   win=int(p['usertype']=='winner' and not g['timeout'])
   t=int(r['gameTime']);seat=int(p['position'])
   key=sha(str((g['startDate'],h,seat,model)).encode())
   utility=2*win+.3*win*max(0,1-t/1800000)+.25*p['kills']/max(1,p['kills']+p['droidsLost'])+.2*(p['droids']-b['droids'])/150
   row=dict(id=key,seat=seat,model=model,map=h,win=win,sec=t/1000,frames=list(self.frames),utility=utility,net=net)
   added=train(self.db,row);self.done=True
   print('RBot training:', 'updated' if added else 'duplicate',len(self.frames),'frames',flush=True)
  except Exception as e:print('RBot training skipped',type(e).__name__,flush=True)
