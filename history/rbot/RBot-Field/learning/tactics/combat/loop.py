from evolve import *
def spar(net):
 # The challenger plays the previous production policy and a frozen earlier generation.
 # Only telemetry labels change for the sparring partner.
 veteran=read('population.json')[0]['net']
 Path('ancestor.js').write_text(render(veteran).replace('debug("XP ','debug("OPPXP ').replace('debug("LEARN ','debug("OPPLEARN '))
 Path('previous.js').write_text(Path('parent.js').read_text().replace('debug("LEARN ','debug("OPPLEARN '))
 nets=[net,veteran]
 for j in range(2):
  nets.append([mutate(w,random.Random(740+3*j+c),.23) if w else [] for c,w in enumerate(net)])
 jobs=[(j*4+i,o,750000+i,w) for j,w in enumerate(nets) for i,o in enumerate(['ancestor','ancestor','previous','previous'])]
 rr=batch('spar',jobs)
 scores=[sum(r['reward'] for r in rr if r['id']//4==j) for j in range(4)]
 save('spar.json',dict(scores=scores,nets=nets))
 return nets[scores.index(max(scores))]
if __name__=='__main__':
 while len(list(Path('probe').glob('*.json')))<10:time.sleep(2)
 champ=optimize()
 rival=spar(champ)
 if rival!=champ:
  a=evaluate('validation',champ,764000,2,['bfc_trainer','volley'])
  b=evaluate('validation2',rival,764000,2,['bfc_trainer','volley'])
  if sum(r['reward'] for r in b)>sum(r['reward'] for r in a):champ=rival
 evaluate('evalA',champ,780000)
