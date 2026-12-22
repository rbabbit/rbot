from pathlib import Path
import zipfile,json
p=Path.home()/'duel4d/match78/deep'
names={}
with zipfile.ZipFile(Path.home()/'rb-field-kit/data/mp.wz') as z:
 for n in ['weapons','body','propulsion','structure']:
  if 'stats/'+n+'.json' in z.namelist():
   for k,d in json.loads(z.read('stats/'+n+'.json')).items():names[k]=d.get('name',k)
src=Path('extract.py').read_text()
exec(src[:src.index('p=pathlib')]+src[src.index('meta={}'):].replace('m,k,i]','m,k,i,*v[12:14],[]]\n if v[0]=="D" and m!=(meta[j][-1][-1][1] if meta[j][-1] else meta[j][3]):meta[j][-1].append([len(frames)-1,m])').replace('data.b64','test78.b64'))
used={k:names.get(k,k) for d in meta.values() for k in [d[2],*d[6:-1]]}
print(used)
Path('names78.json').write_text(json.dumps(used))
