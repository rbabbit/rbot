"""Offline contextual two-action learner. Only training logs enter this file."""
from make import *
from collections import defaultdict
from statistics import mean
import re,sys
model=root/'model.json'
def load():
 return json.loads(model.read_text()) if model.exists() else {'games':0,'scores':{},'table':{},'seeds':[]}
def learn(directory,i):
 p=root/directory/f'{i}.log'
 s=p.read_text()
 seed=int(re.search(r'Fixture seed (\d+)',s)[1])
 assert seed>=967000 and (p.with_suffix('.wzrp')).stat().st_size>10000
 assert '"train": true' in p.with_suffix('.js').read_text()
 assert not any(x in s for x in ['ReferenceError:', 'SyntaxError:', 'TypeError:','error   |'])
 end=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
 game=end['game']
 assert not game['cheated'] and game['mapHash'].startswith('549144b487905dd39435')
 player=end['playerData'][i%2]
 assert player['ai']['scriptName']=='adaptive.js'
 outcome=-.6 if game['timeout'] else 1 if player['usertype']=='winner' else -1
 m=load()
 if seed in m['seeds']:return
 fields={int(t):int(f) for t,f in re.findall(r'^FIELD (\d+) \d+ \d+ (-?\d+)',s,re.M)}
 groups=defaultdict(list)
 for line in s.splitlines():
  if not line.startswith('MOVE5 '):continue
  _,t,area,key,act,n,k,l,advance,hp,cleared=line.split()
  if not int(n):continue
  # Do not let fresh construction masquerade as saved base health.
  attrition=(int(k)-int(l))/max(6,int(k)+int(l))
  safety=min(0,int(hp)/100)/4+int(cleared)/12
  progress=int(advance)/10
  if area in ('timing','flank'):
   # Include the next minute: walking through the gates takes several ticks.
   t=int(t)
   f0=fields[min(fields,key=lambda x:abs(x-t))]
   f1=fields[min(fields,key=lambda x:abs(x-t-60000))]
   progress=(f1-f0)/30
  value=attrition+(.7 if area in ('timing','flank') else .12)*progress+(1 if area=='defence' else .4)*safety
  groups[key,int(act)].append(max(-2,min(2,value)))
 assert groups
 for (key,act),values in groups.items():
  # A long losing game cannot outweigh multiple shorter games.
  stat=m['scores'].setdefault(key,[[0,0,0],[0,0,0]])[act]
  stat[0]+=1;stat[1]+=mean(values)+.55*outcome;stat[2]+=len(values)
 for key,arms in m['scores'].items():
  a,b=arms
  if min(a[0],b[0])>=2:
   m['table'][key]=int(b[1]/b[0]>a[1]/a[0]+.01)
 m['games']+=1;m['seeds'].append(seed)
 tmp=model.with_suffix('.tmp')
 tmp.write_text(json.dumps(m,indent=1,sort_keys=True));tmp.replace(model)
 with (root/'history.jsonl').open('a') as f:f.write(json.dumps([seed,outcome,m['table']])+'\n')
if __name__=='__main__':
 for i in range(int(sys.argv[2]),int(sys.argv[3])):learn(sys.argv[1],i)
 m=load()
 for k,v in sorted(m['scores'].items()):print(k,[(a,round(b/max(a,1),3),c) for a,b,c in v],m['table'].get(k,'-'))
