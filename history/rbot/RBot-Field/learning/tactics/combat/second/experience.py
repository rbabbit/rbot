"""Local, no-network experience exchange. Promote only validated offline models."""
from coach import *
import sqlite3
HASH='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
def digest(data):return hashlib.sha256(data).hexdigest()
def ingest(log,source,db,seat=0):
 # Emit only tactics and outcomes, never identity, chat, or network fields.
 s=Path(log).read_text(errors='replace')
 reports=re.findall('__REPORTextended__(.+)',s)
 if not reports:return False
 r=json.JSONDecoder().raw_decode(reports[-1])[0]
 if r['game']['mapHash']!=HASH or r['game']['maxPlayers']!=2 or r['game'].get('cheated'):raise ValueError('unsupported match')
 p,b=r['playerData'][seat],r['playerData'][1-seat]
 if p['position']!=seat or (not r['game']['timeout'] and p['usertype'] not in ('winner','loser')):raise ValueError('unsupported slot')
 frames=[list(map(int,a.split())) for a in re.findall('^XP ([0-9 -]+)',s,re.M)]
 if not frames or not all(len(x)==11 for x in frames):return False
 source=Path(source).read_bytes()
 net=json.JSONDecoder().raw_decode(source.decode().split('const net=',1)[1])[0]
 stamp=r['game']['startDate']
 model=digest(source)
 key=digest(str((stamp,HASH,seat,model)).encode())
 win=int(p['usertype']=='winner' and not r['game']['timeout'])
 utility=2*win+.3*win*max(0,1-r['gameTime']/1800000)+.25*p['kills']/max(1,p['kills']+p['droidsLost'])+.2*(p['droids']-b['droids'])/150+.1*frames[-1][4]/120
 obj=dict(id=key,model=model,seat=seat,net=net,win=win,utility=utility,frames=frames[-180:],sec=r['gameTime']/1000)
 with sqlite3.connect(db) as conn:
  conn.execute('CREATE TABLE IF NOT EXISTS games(id TEXT PRIMARY KEY,data TEXT NOT NULL)')
  added=conn.execute('INSERT OR IGNORE INTO games VALUES (?,?)',(key,json.dumps(obj))).rowcount
  conn.execute('DELETE FROM games WHERE rowid NOT IN (SELECT rowid FROM games ORDER BY rowid DESC LIMIT 256)')
 return bool(added)
def transfer(db,pc):
 # A local directory models a PC sync destination. Nothing leaves this machine.
 pc=Path(pc);pc.mkdir(exist_ok=True)
 with sqlite3.connect(db) as conn:
  for key,data in conn.execute('SELECT id,data FROM games'):
   if not (pc/(key+'.json')).exists():save(pc/(key+'.json'),json.loads(data))
def update(pc,incumbent,output):
 # Regularised mean policy reward per contact class. A new child is
 # only an offline proposal and must pass fresh games before promotion.
 rows=[read(p) for p in sorted(Path(pc).glob('*.json'))]
 if not rows:raise ValueError('no experience')
 by={}
 for r in rows:
  for c in {f[1] for f in r['frames']}:
   if c<0 or c>=len(incumbent) or not r['net'][c] or not incumbent[c]:continue
   if len(r['net'])>=5 and r['seat']==0 and c in (0,1):continue
   k=(c,tuple(r['net'][c]));by.setdefault(k,[]).append(r['utility'])
 net=incumbent.copy()
 for c in range(len(net)):
  estimates=[(sum(scores)/(len(scores)+1),w) for (j,w),scores in by.items() if c==j]
  if estimates:
   score,elite=max(estimates)
   net[c]=mutate(list(elite),random.Random(rows[-1]['id']+str(c)),.1 if score>.8 else .4)+list(elite[17:])
 save(output,dict(samples=len(rows),estimates=[dict(context=c,w=w,count=len(rs),value=sum(rs)/(len(rs)+1)) for (c,w),rs in by.items()],net=net))
 return net
def qualifies(vals):
 return len(vals)==28 and sum(x['win'] for x in vals)>=26
def promote(root,folder):
 root=Path(root);root.mkdir(exist_ok=True)
 code=Path(folder+'.js').read_text()
 net=read(folder+'.weights.json')
 if not __debug__ or code!=render(net):raise ValueError("invalid model or disabled checks")
 vals=[]
 for i in range(28):
  f=Path(folder)/str(i)
  r=read(f.with_suffix('.json'))
  assert r['net']==net and r['side']==i%2 and r['opp']==(train+holdout)[i//2%7]
  rec=result(f.with_suffix('.log'),r['opp'],r['seed'])
  assert all(r[k]==v for k,v in rec.items())
  vals.append(rec)
 assert len(set(r['seed'] for r in vals))==28
 if not qualifies(vals):return False
 if (root/'active.js').exists():
  active=(root/'active.js').read_bytes()
  for f in Path('.').glob('*.weights.json'):
   a=Path(str(f).split('.weights.json')[0])
   src=Path(str(a)+'.js')
   if src.exists() and src.read_bytes()!=code.encode() and src.read_bytes()==active and all((a/f'{j}.json').exists() for j in range(28)):
    if sum(read(a/f'{j}.json')['win'] for j in range(28))>=sum(t['win'] for t in vals):return False
 old=root/'active.js';tmp=root/'staged.js'
 if old.exists() and old.read_text()==code:return True
 tmp.write_text(code)
 if old.exists():shutil.copyfile(old,root/'previous.js')
 tmp.replace(old)
 return True
def rollback(root):
 root=Path(root)
 shutil.copyfile(root/'previous.js',root/'staged.js')
 (root/'staged.js').replace(root/'active.js')
if __name__=='__main__':
 sim=Path.home()/'rb-combat-sim'
 db=sim/'records.db'
 print('new',ingest(sim/'host.log',sim/'candidate.js',db))
 transfer(db,'inbox')
 net=update('inbox',read('evalB.weights.json'),'proposal.json')
 print('records',read('proposal.json')['samples'],'estimates',len(read('proposal.json')['estimates']))
