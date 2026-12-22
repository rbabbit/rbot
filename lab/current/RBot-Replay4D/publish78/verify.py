import json,urllib.request as u,hashlib
url='https://wz2100.uk/bot/'
a=json.load(u.urlopen(url+'archive/index.json'))
manifest=json.load(open('manifest.json'))
for r in a.values():
 i=str(r['id'])
 with u.urlopen(url+'watch?game='+i,timeout=25) as f:assert b'v5/watch.js' in f.read()
 with u.urlopen(url+'archive/'+i+'.r4',timeout=70) as f:
  d=f.read()
  assert len(d)==r['view'] and hashlib.sha256(d).hexdigest()==manifest[i+'.r4'][0],i
 with u.urlopen(url+'archive/'+i+'.zip',timeout=25) as f:assert hashlib.sha256(f.read()).hexdigest()==manifest[i+'.r4'][2]
 print(i,flush=True)
