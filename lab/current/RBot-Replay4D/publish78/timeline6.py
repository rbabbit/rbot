from pathlib import Path
import json,re,gzip
def timeline(folder):
 logs=list((folder/'logs').glob('gamelog*'))
 if len(logs)!=1:raise ValueError('log count')
 scores=[];tech=[]
 for l in logs[0].open():
  if not l.startswith('__REPORT'):continue
  x=json.JSONDecoder().raw_decode(l[l.index('{'):])[0]
  ps=sorted(x['playerData'],key=lambda p:p['index'])
  assert [p['index'] for p in ps]==[0,1]
  pos={p['position']:p['index'] for p in ps}
  scores.append([int(x['gameTime']),*[int(p['kills']) for p in ps]])
  if 'researchComplete' in x and isinstance(x['researchComplete'],list):
   tech=sorted([[int(e['time']),pos[e['position']],e['name']] for e in x['researchComplete'] if e['position'] in pos and re.fullmatch('[A-Za-z0-9._-]{1,120}',e['name'])])
 if not scores:raise ValueError('scores')
 return dict(scores=scores,events=tech)
if __name__=='__main__':
 root=Path('/home/punkech/motion78/regen')
 out={};parts=set()
 for f in root.glob('*.r4'):
  i=f.stem;t=timeline(root/i/'home');out[i]=t
  b=gzip.open(f).read();m=json.loads(b[-4-int.from_bytes(b[-4:],'little'):-4])
  parts.update((a[2],a[6],a[7]) for a in m if not a[1])
  print(i,len(t['events']),len(t['scores']),t['scores'][-1])
 json.dump(out,open('allStats.json','w'));json.dump(list(parts),open('parts.json','w'))
