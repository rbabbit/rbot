from evolve import *
def spar():
 primary=read('../population.json')[-1]['net']
 candidates=[]
 for j in range(5):
  rng=random.Random(973+j)
  w=mutate(initial,rng,.86)
  w[12]=[315,365,415,475,550][j]
  w[13]=[64,73,79,84,88][j]
  w[14]=-1
  w.extend([rng.randrange(12),rng.randint(2,6)])
  candidates.append(primary+[w])
 jobs=[(j*4+i,o,790000+i,w) for j,w in enumerate(candidates) for i,o in enumerate(['ancestor','ancestor','previous','previous'])]
 rr=batch('defend2',jobs)
 scores=[sum(r['reward'] for r in rr if r['id']//4==j) for j in range(len(candidates))]
 save('defend.json',dict(scores=scores,nets=candidates))
 print('defend',scores,flush=True)
if __name__=='__main__':spar()
