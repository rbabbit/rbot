import json,re,sys,collections
from pathlib import Path
folder,script=sys.argv[1:3]
total=collections.Counter()
for f in sorted(Path(folder).glob('*.log')):
 i=int(f.stem)%2
 s=f.read_text(errors='replace')
 if 'exited normally' not in s:
  print(f.stem,'running',re.findall('gameTime: (\\d+)',s)[-1:]);continue
 assert 'Local AI loaded 1' in s and not re.search(r'error +\||Uncaught exception|fatal +\|',s)
 r=json.JSONDecoder().raw_decode(re.findall('__REPORTextended__(.+)',s)[-1])[0]
 p,q=r['playerData'][i],r['playerData'][1-i]
 assert p['ai']['scriptName']==script+'.js' and q['ai']['scriptName']=='gap.js'
 assert r['game']['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
 assert f.with_suffix('.wzrp').stat().st_size>10000
 u=re.findall(r'RBUNIT (\d+) (\w+) (\w+)',s)
 assert len(u)==p['droidsBuilt'] and all(m in ('HalfTrack','CyborgLegs') for _,b,m in u)
 def first(k):
  a=re.findall('^'+k+' (\\d+)',s,re.M)
  if a:total[k]+=1
  return int(a[0])//1000 if a else '-'
 total[p['usertype']]+=1
 print(f.stem,'NS'[i],p['usertype'],r['gameTime']//1000,'guard',first('GUARD'),'entry',first('ENTER'),'damage',first('DAMAGE'),'sortie',first('SORTIE'),'push',first('COUNTER') if 'COUNTER ' in s else first('RBOT PUSH [01]'))
print(dict(total))
