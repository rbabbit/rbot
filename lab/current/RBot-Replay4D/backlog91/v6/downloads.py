import hashlib,json,urllib.request,zipfile,io
from pathlib import Path
ledger=json.loads(Path('v6/live/verified.json').read_bytes())
def get(path):
 with urllib.request.urlopen('https://wz2100.uk/bot/'+path,timeout=40) as r:return r.read()
entries=json.loads(get('archive/index.json'))
for g in entries.values():
 name=str(g['id'])+'.zip'
 buf=get('archive/'+name)
 assert hashlib.sha256(buf).hexdigest()==ledger[name]['sha']
 with zipfile.ZipFile(io.BytesIO(buf)) as z:
  assert len(z.namelist())==1 and z.testzip()==None and z.read(z.namelist()[0])[:4]==b'WZrp'
 print(name,len(buf),flush=True)
