from pathlib import Path
import re,sys,json
for arg in sys.argv[1:]:
 for p in sorted(Path(arg).glob('*.log'),key=lambda x:int(x.stem)):
  s=p.read_text()
  def last(k):
   v=re.findall('^'+k+' (.*)',s,re.M)
   return v[-1] if v else ''
  if not last('CANNON_CHOICE'):continue
  k=last('CANNON_CHOICE').split(',')[1]
  t=last('BRAND' if k=='Brandox3' else 'CLASSIC')
  if '__REPORTextended__' in s:
   a=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0];r=a['playerData'][int(p.stem)%2]
   print(p.stem,k,r['usertype'],a['gameTime']//1000,r['kills'],r['droidsLost'])
  else:print(p.stem,k,t,last('CHECK').split(' ')[10:11])
