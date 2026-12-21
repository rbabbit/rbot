from coach import *
# Learn separate weights for early rocket pressure and other ground contact.
# All scores come from completed Warzone games, including draws at 30 minutes.
def rank(rows,ctx):
 by={}
 for r in rows:
  key=tuple(r['net'][ctx])
  by.setdefault(key,[]).append(r['reward'])
 return sorted([(statistics.mean(v),list(k)) for k,v in by.items()],reverse=True)
def optimize(generations=3):
 population=[read(p) for p in Path('probe').glob('*.json')]
 assert len(population)==10
 ctxs=['bfc_trainer','volley']
 history=[]
 for gen in range(generations):
  nextNets=[];champ=[]
  for c,o in enumerate(ctxs):
   rs=[r for r in population if r['opp']==o]
   ranked=rank(rs,c)
   best=ranked[0][1];champ.append(best)
   mean=[round(.7*x+.3*y,5) for x,y in zip(best,ranked[1][1])]
   rng=random.Random(882+10*gen+c)
   nextNets.append([best,mean]+[mutate(mean,rng,k) for k in [.33,.63,1.2]])
  champ+=[[],[]]
  history.append(dict(epoch=gen,net=champ,results=[{k:r[k] for k in ('opp','side','reward','win','seed','id')} for r in population]))
  save('population.json',history)
  print('generation',gen,[(r['id'],r['opp'],r['reward']) for r in population if r['win']],flush=True)
  if gen==generations-1:break
  jobs=[]
  for j in range(5):
   net=[n[j] for n in nextNets]+[[],[]]
   for c,o in enumerate(ctxs):
    for side in [1,0]:
     jobs.append((4*j+2*c+side,o,711000+gen*50+c*2+side,net))
  population=batch('pop'+str(gen+1),jobs)
 return champ
def evaluate(folder,net,seed,reps=4,enemies=train+holdout):
 save(folder+'.weights.json',net)
 Path(folder+'.js').write_text(render(net))
 rows=batch(folder,[(i,enemies[(i//2)%len(enemies)],seed+i,net) for i in range(reps*len(enemies))])
 print(folder,'win',sum(r['win'] for r in rows),'of',len(rows),flush=True)
 return rows
if __name__=='__main__':
 champ=optimize()
 evaluate('evalA',champ,720000)
