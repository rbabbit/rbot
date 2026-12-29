"""Two-timescale neural actor-critic with replay imitation and factual action-value regression."""
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np
from native import *
from collections import Counter,defaultdict
import struct
def readNum(b,i):
 v=0
 for a,m in zip((78,95,32,70,0),(1,78,7410,237120,16598400)):
  byte=b[i];i+=1
  if byte<256-a:return v+byte*m,i
  v+=(256-a+255-byte)*m
 raise ValueError('bad integer')
def packets(n,rs):
 f=Path(rs[n-1]['job'])/'match.wzrp'
 b=f.read_bytes()
 assert b[:4]==b'WZrp' and hashlib.sha256(b).hexdigest()==rs[n-1]['replay']
 i=int.from_bytes(b[4:8],'big')+8
 assert json.loads(b[8:i])['replayFormatVer']==3
 i+=8+int.from_bytes(b[i+4:i+8],'big')
 t=0
 while True:
  _,k,size=struct.unpack_from('>BBH',b,i)
  v=b[i+4:i+4+size];i+=4+size
  if k==255:break
  if k==120:
   lat,j=readNum(v,0)
   t,j=readNum(v,j)
   assert j+4==len(v)
  else:
   yield t,k,v

ACTIONS={'high':['anti-armour','siege','combined'],'low':['move','patrol','pull back']}
def new(d,seed):
    rng=np.random.default_rng(seed)
    return dict(w=rng.normal(0,.18,(24,d)),b=np.zeros(24),actor=rng.normal(0,.04,(3,24)),bias=np.zeros(3),
                q=np.zeros((3,24)),offset=np.zeros(3))
def as_model(d):
    return {k:np.asarray(v,dtype=float).copy() for k,v in d.items()}
def forward(net,x):
    h=np.tanh(x@net['w'].T+net['b'])
    z=h@net['actor'].T+net['bias'];p=np.exp(z-z.max(1,keepdims=True))
    return h,p/p.sum(1,keepdims=True),h@net['q'].T+net['offset']
def step(net,x,action,lr,adv=None,ret=None):
    h,p,q=forward(net,x)
    mask=np.eye(3)[action]
    dz=(p-mask)/len(x)
    dq=np.zeros_like(q)
    if adv is not None:
        dz*=adv[:,None]
        dq=mask*np.clip(q-ret[:,None],-1.,1.)/len(x)
    dh=(dz@net['actor']+dq@net['q'])*(1-h*h)
    for k,g in [('w',dh.T@x),('b',dh.sum(0)),('actor',dz.T@h),('bias',dz.sum(0)),
                ('q',dq.T@h),('offset',dq.sum(0))]:
        net[k]-=lr*np.clip(g,-1.,1.)
def imitate(net,x,a,rounds,lr=.12):
    x=np.asarray(x); a=np.array(a,int)
    if not len(a):return None
    def loss():
        p=forward(net,x)[1]
        return float(-np.log(p[np.arange(len(a)),a]+1e-12).mean())
    before=loss()
    for _ in range(rounds):step(net,x,a,lr)
    return dict(examples=len(a),labels=np.bincount(a,minlength=3).tolist(),before=before,after=loss())
def purpose(name):
    if name in ('Rocket-Pod','Rocket-LtA-T','Rocket-HvyA-T','Missile-A-T','Cyb-Hvywpn-TK','Cyb-Hvywpn-A-T'):return 0
    if name in ('Rocket-MRL','Rocket-MRL-Hvy','Missile-MdArt','MortarEMP'):return 1
    return 2
def posture(v):
    # Labels describe primary order packets in a decision interval. They are not hidden AI state.
    counts=[v[2],v[31],v[13]+v[14]]
    return int(np.argmax(counts)) if sum(counts) else None
def snapshots(job):
    raw=(job/'engine.log').read_text(errors='replace')
    end=json.JSONDecoder().raw_decode(raw.rsplit('__REPORTextended__',1)[1])[0]
    assert end['playerData'][1]['ai']['scriptName']=='bfc_trainer.js' and end['playerData'][1]['usertype']=='winner'
    frames={0:[4,4,2500,66,66]}
    for s in raw.split('Game State [gameTime: ')[1:]:
        t=int(s.split(']')[0]);rows=[]
        for l in s.splitlines()[:9]:
            if re.match(r'^\s*[01]\s*\|',l):rows.append(l.split('|'))
        if len(rows)==2:
            a,b=rows
            frames[t]=[int(b[5]),int(a[5]),int(b[6]),int(b[4].split()[0]),int(a[4].split()[0])]
    return frames
def pretrain(dest):
    rs=sorted(read(ROOT/'battlefield-1000/memory.json')['results'],key=lambda r:r['num'])
    nets={'high':new(56,704),'low':new(59,705)}
    X={'low':[],'high':[]};A={'low':[],'high':[]};source=[]
    for n in range(1,1001,40):
        r=rs[n-1]
        if r['outcome']!=-1:continue
        frames=snapshots(Path(r['job']))
        production=defaultdict(Counter);commands=defaultdict(Counter)
        for t,k,v in packets(n,rs):
            if v[0]!=1:continue
            if k==112 and v[1]!=2:commands[t//600][v[2]]+=1
            if k==113:
                _,j=readNum(v,1)
                if v[j]==0:
                    size,start=readNum(v,j+1)
                    production[t//30000][purpose(v[start:start+size].decode('utf8'))]+=1
        def obs(t):
            own,opp,power,base,foe=frames[max(k for k in frames if k<=t)]
            return [t/5400000,own/150,opp/150,min(3,power/3000),base/80,foe/80,(own-opp)/150]+[0.]*49
        def label(t):return production[t].most_common(1)[0][0] if production[t] else 2
        for t in sorted(production):
            X['high'].append(obs(t*30000));A['high'].append(label(t))
        for s,v in sorted(commands.items()):
            a=posture(v)
            if a is None:continue
            X['low'].append(obs(s*600)+np.eye(3)[label(s//50)].tolist());A['low'].append(a)
        source.append(dict(match=n,replay=r['replay']))
    report=dict(sources=source)
    for key in nets:
        report[key]=imitate(nets[key],X[key],A[key],26)
        assert report[key]['after']<report[key]['before']
    save(dest/'imitation.json',report)
    np.savez_compressed(dest/'expert.npz',**{k:np.array(v) for k,v in X.items()},**{'a'+k:np.array(v) for k,v in A.items()})
    return {k:{i:a.tolist() for i,a in net.items()} for k,net in nets.items()}
def load_frames(path,tag):
    marker=tag+'@'
    with path.open(encoding='utf8',errors='replace') as f:
        return [json.loads(s[len(marker):]) for s in f if s.startswith(marker)]
