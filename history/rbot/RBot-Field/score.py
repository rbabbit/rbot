import json,re,sys,hashlib,statistics
from pathlib import Path
folder=Path(sys.argv[1])
bot=sys.argv[2]+'.js'
ok=[]
for n in range(10):
 f=folder/(str(n)+'.log')
 if not f.exists():continue
 s=f.read_text(errors='replace')
 a=re.findall('__REPORTextended__(.+)',s)
 if not a or 'exited normally' not in s:
  times=re.findall(r'Game State .gameTime: (\d+)',s)
  print(n,'progress',int(times[-1])//1000 if times else '-')
  continue
 r=json.JSONDecoder().raw_decode(a[-1])[0]
 assert 'Local AI loaded 1' in s and not re.search(r'error +\||Uncaught exception|fatal +\|',s)
 i=n%2
 p,b=r['playerData'][i],r['playerData'][1-i]
 assert p['ai']['scriptName']==bot and b['ai']['scriptName']=='bfc_trainer.js'
 assert r['game']['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
 assert f.with_suffix('.wzrp').stat().st_size>10000
 borg=[x['name'] for x in r['researchComplete'] if x['position']==i and x['name'].startswith('R-Cyborg')]
 assert 'R-Cyborg-Metals01' in borg
 push=re.findall('RBOT PUSH . (\\d+) ',s)
 print(n,'NS'[i],p['usertype'],r['gameTime']//1000,'built',p['droidsBuilt'],'left',p['droids'],'borg research',len(borg),'AC','R-Cyborg-Hvywpn-Acannon' in borg,'attack',push)
 ok.append(p['usertype']=='winner')
print('wins',sum(ok),'finished',len(ok))
