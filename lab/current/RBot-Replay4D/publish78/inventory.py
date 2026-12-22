from pathlib import Path
import json,gzip,struct,hashlib
kits=json.load(open('../full78.json'))[2];missing=set();allkeys=set();manifest={}
for f in Path('.').glob('*.r4'):
 raw=f.read_bytes();d=gzip.decompress(raw);n=int.from_bytes(d[-4:],'little')
 for m in json.loads(d[-4-n:-4]):
  key=(m[2],) if m[1] else (m[6],m[7],m[2])
  allkeys.add(key)
  if ''.join(key) not in kits:missing.add(key)
 manifest[f.name]=[hashlib.sha256(raw).hexdigest(),len(raw),hashlib.sha256(f.with_suffix('.zip').read_bytes()).hexdigest()]
json.dump(manifest,open('manifest.json','w'));json.dump(sorted(missing),open('missing.json','w'));print(len(allkeys),len(missing));print(sorted(missing))
