from model import *
import statistics,hashlib
def save(p,d):
 p=Path(p);q=p.with_suffix('.new');q.write_text(json.dumps(d));q.replace(p)
def read(p):return json.loads(Path(p).read_text())
def render(net):
 s=Path('parent.js').read_text()
 def sub(a,b):
  nonlocal s
  assert a in s,a
  s=s.replace(a,b,1)
 sub(' cover(aa,planes,line);',''' cover(aa,planes,line);
 perceive(army,enemies);
 if(!released&&W.length&&gameTime>W[12]*1000&&army.length>=W[13]){
  released=true;debug("POLICY_ADVANCE "+gameTime);
 }''')
 sub('if(!released&&chosen&&posture','if(!W.length&&!released&&chosen&&posture')
 sub('if(!released&&!(posture','if((!W.length||W[14]>0)&&!released&&!(posture')
 sub('if(!released&&!(chosen','if((!W.length||W[15]>0)&&!released&&!(chosen')
 sub('if(quiet()&&(campSeen','if(!W.length&&quiet()&&(campSeen')
 sub('if(!released&&((readyGun','if(!released&&((!W.length&&readyGun')
 sub('|| (readyGun>=65','|| (!W.length&&readyGun>=65')
 sub('  if(near&&fallback','''  if(localOrder(d,near,gap,range,lane,enemies,army,buildings))continue;
  if(near&&fallback''')
 sub('if(near&&fallback','if(!W.length&&near&&fallback')
 sub('if(posture!==0&&near','if(!W.length&&posture!==0&&near')
 sub('const lane=(Math.floor(d.id/2)%15-7)*[1.45,.85,1.8][posture];','const lane=(Math.floor(d.id/2)%15-7)*(W.length?W[16]:[1.45,.85,1.8][posture]);')
 sub('const pos={x:5+((k*7)%12)*2,y:wallY-Math.sign(uy)*(3+3*Math.floor(k/12))};','const pos=hardpoint(k);')
 sub('orderDroidBuild(d,DORDER_BUILD,"WallTower02",loc.x,loc.y))idle.splice(idle.indexOf(d),1);','orderDroidBuild(d,DORDER_BUILD,"WallTower02",loc.x,loc.y)){orders[3]++;idle.splice(idle.indexOf(d),1);}')
 return 'const net='+json.dumps(net)+';\n'+Path('tactics.js' if len(net[0])>19 else 'control.js').read_text()+s
# Real-valued actor parameters, optimised by reward-weighted population search.
initial=[-1,.9,.5,1,.25,.55,4,.4,.2,-1.4,-3,4,790,94,-1,-1,1.45]
scale=[.85,.7,.8,.8,.6,.31,1.7,.65,.8,1.3,4,3,195,18,1.3,1.3,.52]
def mutate(w,rng,a):
 q=[round(x+rng.gauss(0,s*a),4) for x,s in zip(w,scale)]
 for i,l,h in [(5,0,1),(6,2,8),(12,300,1070),(13,55,127),(16,.4,2)]:
  q[i]=max(l,min(h,q[i]))
 return q
def game(folder,i,o,seed,net):
 f=play(folder,i,o,seed,render(net))
 r=result(f,o,seed)
 s=f.read_text()
 frames=[list(map(int,a.split())) for a in re.findall('^XP ([0-9 -]+)',s,re.M)]
 assert frames and len(frames[-1])==11
 stats=json.JSONDecoder().raw_decode(re.findall('__REPORTextended__(.+)',s)[-1])[0]['playerData']
 enemy=stats[1-i%2]
 r.update(net=net,orders=frames[-1][7:],modes=sorted(set(x[1] for x in frames)),enemyArmy=enemy['droids'])
 r['reward']=round(2*r['win']+.3*r['win']*(1-r['sec']/1800)+.25*r['kills']/max(1,r['kills']+r['lost'])+.15*r['factories']/10+.2*(stats[i%2]['droids']-enemy['droids'])/150+.1*frames[-1][4]/120,6)
 save(f.with_suffix('.json'),r)
 print(folder,i,o,r['outcome'],r['sec'],r['orders'],r['reward'],flush=True)
 return r
def batch(folder,jobs):
 Path(folder).mkdir(exist_ok=True)
 def run(job):
  p=Path(folder)/f'{job[0]}.json'
  if not p.exists():return game(folder,*job)
  r=read(p)
  if [r[k] for k in ('id','opp','seed','net')]!=list(job):raise ValueError('incompatible cached run')
  return r
 with cf.ThreadPoolExecutor(12) as ex:return list(ex.map(run,jobs))
if __name__=='__main__':
 jobs=[]
 for j in range(5):
  w=initial if not j else mutate(initial,random.Random(j),1)
  for k,o in enumerate(['bfc_trainer','volley']):
   jobs.append((j*4+k*2+1,o,710000+k,[w,w,[],[]]))
 batch('probe',jobs)
