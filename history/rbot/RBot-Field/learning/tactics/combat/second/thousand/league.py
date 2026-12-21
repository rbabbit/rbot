from base import *
from collections import Counter
def opponent(name,net):
 # Only change the local diagnostic prefixes on sparring partners.
 text=render(net)
 for label in ['XP ','LEARN ','RBUNIT ','FIELD ']:
  text=text.replace('debug("'+label,'debug("RIVAL'+label)
 Path(name+'.js').write_text(text)
def extended(net):
 return [((w+[0,3])[:19]+[0,0,0]) if w else [] for w in net]
def child(parent,rng,amplitude):
 out=[]
 for i,w in enumerate(parent):
  if not w:out.append([]);continue
  z=mutate(w,rng,amplitude)+w[17:19]
  for j,sd,low,hi in [(19,1,0,3),(20,.9,-1,2),(21,5,-2,10)]:
   z.append(round(max(low,min(hi,w[j]+rng.gauss(0,sd*amplitude))),4))
  out.append(z)
 return out
def score(r):
 return 3*r['win']+.45*(1-r['sec']/1800)*r['win']+.25*r['kills']/max(1,r['kills']+r['lost'])+.1*r['factories']/10-.2*int(r['outcome']=='loser')
def league():
 opponent('champion',champ)
 parent=extended(champ)
 archive=[]
 best=parent
 for g in range(6):
  rng=random.Random(77866+g)
  rival='frozen'+str(g)
  opponent(rival,best)
  nets=[parent,best if g else child(parent,rng,.25)]
  for i in range(8):
   n=child(parent if i%2==0 else best,rng,[.14,.28,.47,.8][i//2])
   if g==0:
    for c in [0,1,4]:
     n[c][19:]=[rng.choice([.08,.3,.7,1.3]),rng.choice([0,.3,.7]),rng.choice([0,2,5])]
    n[4][12]=[300,330,365,395,465,550,670,800][i]
    n[4][13]=[55,72,82,92,105,112,110,95][i]
   nets.append(n)
  games=['champion','bfc_trainer','volley',rival,['classic','air','gap','turtle','flame','classic'][g]]
  folder='gen'+str(g)
  save(folder+'.nets.json',nets)
  jobs=[(10*j+i,games[i//2],1200000+g*1000+i,w) for j,w in enumerate(nets) for i in range(10)]
  rows=batch(folder,jobs)
  groups=[rows[j*10:j*10+10] for j in range(10)]
  ranking=sorted(range(10),key=lambda j:sum(score(r) for r in groups[j]),reverse=True)
  best=nets[ranking[0]]
  # Fit each contact type only to games in which the actor actually ran.
  parent=[]
  for c in range(5):
   if not best[c]:parent.append([]);continue
   def merit(j):
    vals=[score(r) for r in groups[j] if c in r['modes'] and (c==4 or r['side']==1)]
    return (sum(vals)+1.5)/(len(vals)+1)
   top=sorted(range(10),key=merit,reverse=True)
   parent.append(nets[top[0]][c])
  archive.append((best,parent))
  save('history.json',archive)
  print('GENERATION',g,[(j,sum(r['win'] for r in groups[j])) for j in ranking],flush=True)
 choices=[]
 for net in [parent,best]+[n for pair in reversed(archive) for n in reversed(pair)]+[extended(champ)]:
  if net not in choices:choices.append(net)
  if len(choices)==5:break
 assert len(choices)==5
 games=train+holdout+['champion','champion','bfc_trainer']
 save('shortlist.json',choices)
 rows=batch('selection',[(j*20+i,games[i//2],1300000+i,w) for j,w in enumerate(choices) for i in range(20)])
 j=max(range(5),key=lambda k:(sum(r['win'] for r in rows[k*20:k*20+20]),sum(score(r) for r in rows[k*20:k*20+20])))
 net=choices[j]
 print('SELECTED',j,flush=True)
 save('candidate.json',net)
 Path('candidate.js').write_text(render(net))
 fresh=test('matched',net)
 duel=batch('duel',[(i,'champion',1400000+i,net) for i in range(100)])
 print('RESULT',sum(r['win'] for r in fresh),Counter(r['outcome'] for r in duel))
if __name__=='__main__':league()
