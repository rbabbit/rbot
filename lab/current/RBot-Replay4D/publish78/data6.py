import zipfile,json
z=zipfile.ZipFile('C:/Users/punke/Downloads/mp.wz')
stats=[json.loads(z.read('stats/'+n+'.json')) for n in ['body','propulsion','weapons']]
print([p for p in json.load(open('parts.json')) if p[0]!='none' and any(a not in s for a,s in zip([p[1],p[2],p[0]],stats))])
r=json.loads(z.read('stats/research.json'))
ids={n for t in json.load(open('allStats.json')).values() for _,_,n in t['events']}
rows={a['nativeId']:a for a in json.load(open('iconSource.json',encoding='utf8'))['records'] if 'multiplayer' in a['modes']}
print(len(ids),len(r),[(i,r.get(i,{}).get('iconID')) for i in ids if not rows.get(i,{}).get('image')])
print(len(set(a['image'] for i,a in rows.items() if i in r)))
from pathlib import Path
base=zipfile.ZipFile('C:/Users/punke/Downloads/base.wz')
dest=Path('six');dest.mkdir(exist_ok=True)
art={};fallback=[]
for i,o in r.items():
 path=rows.get(i,{}).get('image') or rows.get(o.get('statID'),{}).get('image')
 if not path:
  f=o.get('iconID','').lower()+'.png';src='images/intfac/'+f
  if src not in base.namelist(): print('missing',i);continue
  (dest/f).write_bytes(base.read(src));path='/bot/v5/six/'+f;fallback.append(i)
 art[i]=path
print('fallback',len(fallback),ids.intersection(fallback),ids-art.keys())
json.dump(dict(art=art,power=[{k:v.get('buildPower',0) for k,v in s.items()} for s in stats]),open(dest/'catalog.json','w'))
