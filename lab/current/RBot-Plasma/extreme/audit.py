from pathlib import Path
import sys,json
for name in sys.argv[1:]:
 for path in sorted(Path(name).glob('*.log')):
  s=path.read_text(); events={}
  for line in s.splitlines():
   t=line.split()
   if t:events.setdefault(t[0],[]).append(t[1:])
  print(path,end=' ')
  def clock(ms):
   t=int(ms)//1000
   return f'{t//60}:{t%60:02}'
  m=events.get('EXT',[])
  if not m: print('no stats');continue
  print(clock(m[-1][0]),'phase',m[-1][1],end=' ')
  for k in ['LAUNCH25','STATION','CASTLE','CONVERT','AIR100','BOMB']:
   a=events.get(k,[])
   if a:
    print(k, (str(len(a))+'@'+clock(a[-1][0]) if k in ['CASTLE','STATION'] else clock(a[0][0])),end=' ')
    if k=='CASTLE':
     inside=sum((int(x[2])<40 if path.stem=='0' else int(x[2])>109) for x in a)
     print(f'in/out {inside}/{len(a)-inside}',end=' ')
  print('peak plasma/fort/airFactories/pads/planes/armed/AA', '/'.join(str(max(int(x[i]) for x in m)) for i in [2,3,5,6,7,8,10]),'errors',sum(s.count(x) for x in ['Uncaught','Assert in Warzone','error   |']),end=' ')
  if '__REPORTextended__' in s:
   r=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
   print(r['playerData'][int(path.stem)%2]['usertype'])
  else:print('no verdict')
