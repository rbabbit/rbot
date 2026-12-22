from pathlib import Path
import sys,json,csv
def readmatch(p):
 s=p.read_text();ev={}
 for row in s.splitlines():
  t=row.split()
  if t:ev.setdefault(t[0],[]).append(t[1:])
 i=int(p.stem)
 def rows(k):return ev.get(k,[])
 def first(k):return int(rows(k)[0][0]) if rows(k) else 10**9
 def last(k):return int(rows(k)[-1][0]) if rows(k) else 0
 def clock(ms):
  return '%d:%02d'%(ms//60000,(ms//1000)%60) if 0<ms<10**9 else '-'
 result='Unresolved' if p.with_suffix('.wzrp').exists() else 'Running'
 end=last('EXT')
 if '__REPORTextended__' in s:
  x=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
  a=x['playerData'][i%2]
  assert a['ai']['scriptName']=='adaptive.js' and x['playerData'][1-i%2]['ai']['scriptName']=='brand.js'
  end=x['gameTime']
  result={'winner':'Win','loser':'Loss'}.get(a['usertype'],'Unresolved')
 if any(x in s for x in ('error   |','Uncaught','Assert in Warzone')):result='Check'
 start=next((int(t[0]) for t in rows('BUILD6') if t[1]=='X-Super-Cannon'),10**9)
 inside=sum((int(t[2])<40 if i%2==0 else int(t[2])>109) for t in rows('CASTLE'))
 peak=lambda col:max([int(r[col]) for r in rows('EXT')]+[0])
 return dict(game=i+1,seed=914000+i,spawn=['North','South'][i%2],result=result,duration=clock(end),trucksLost=len(rows('TL')),lostInFirst10=sum(int(r[0])<600000 for r in rows('TL')),lostDuringFortress=sum(start<=int(r[0])<first('CONVERT') for r in rows('TL')),bunkers=len(rows('SITE')),lastBunker=clock(last('SITE')),plasma=len(rows('STATION')),fortresses=len(rows('CASTLE')),inside=inside,outside=len(rows('CASTLE'))-inside,firstFortress=clock(first('CASTLE')),lastFortress=clock(last('CASTLE')),conversion=clock(first('CONVERT')),vtolFactories=peak(5),pads=peak(6),launch100=clock(first('AIR100')),baseOrders=clock(first('BOMB')))
if __name__=='__main__':
 root=Path(sys.argv[1])
 data=[readmatch(p) for p in sorted(root.glob('*.log'))]
 with (root/'results.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
 for d in data:print(*(d[k] for k in 'game result duration trucksLost lostDuringFortress bunkers plasma fortresses pads launch100'.split()))
