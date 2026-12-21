"""One bounded game per idle window, alternating starts. Persist before rehosting."""
import five_policy as five
def tagged(src,side):
 mark=b'debug("MOVE5 "'
 if src.count(mark)!=1:raise ValueError('trial telemetry')
 return src.replace(mark,('debug("EVAL5 '+str(side)+' "').encode())
def compare(d,t,scripts,duel,idle):
 diff=[i for i,(a,b) in enumerate(zip(t['base'],t['candidate'])) if a!=b]
 if len(diff)!=1 or t['base']!=d['champ']:raise ValueError('invalid challenger')
 key=five.KEYS[diff[0]]
 kind=key.split('.')[1]
 scores=t['scores'];idx=len(scores)
 pair=idx//2
 if kind=='other':
  # General movement changes are tested directly, reversing sides for each seed.
  side=idx%2
  players=[tagged(code,i) for i,code in enumerate(scripts[::1-2*side])]
  win,used=duel(*players,t['seed']+pair,ok=idle,check=key)
  score=int(win==side and used[side])
 else:
  # A mirror game cannot exercise the anti-flamer or rocket reaction.
  # Run challenger and incumbent against identical opposition, spawn and seed.
  side=pair%2
  foe='mgflame' if kind=='close' else 'bfc_trainer'
  players=[tagged(scripts[idx%2],side),(five.APP/(foe+'.js')).read_bytes()]
  win,used=duel(*players[::1-2*side],t['seed']+pair,ok=idle,check=key,
                extras=five.APP/'bfc_trainer' if kind=='rockets' else None)
  score=1 if win==side else 0 if win<0 else -1
 if not idle():raise InterruptedError
 t['fails']=0
 scores.append(score)
 t.setdefault('used',[]).append(used[side])
 if kind=='other':
  reject=len(scores)-sum(scores)>1
  promote=len(scores)==8 and sum(scores)>=7
 else:
  pairs=list(zip(scores[::2],scores[1::2]))
  gains=sum(a>b and t['used'][2*i] for i,(a,b) in enumerate(pairs))
  worse=any(a<b for a,b in pairs)
  reject=worse or gains+4-len(pairs)<2
  promote=not reject and len(scores)==8 and gains>=2 and all(x==1 for x in scores[::2])
 if promote:
  d.update(champ=t['candidate'],previous=t['base'],recent=[],trial=None,queue=[],last='Promoted '+key)
 elif reject or len(scores)==8:
  d.update(trial=None,last='Kept champion')
 if not d['trial']:
  d['lastTrial']=dict(key=key,scores=scores,used=t['used'],promoted=promote)
 print('Movement5 trial',key,scores,t['used'],d['last'],flush=True)
