from pathlib import Path
import hashlib,json
def change(file,fn):
 p=Path(file)
 s=p.read_text()
 out=fn(s)
 assert out!=s
 Path(file+'.next').write_bytes(out.encode())
def patch(s):
 a=s.index(" markers=ROOT/")
 b=s.index(" target=PUBLIC/'listed.json'",a)
 markers=s[a:b]
 s=s[:a]+s[b:]
 s=s.replace(" content=encode(visible)",''' visible={k:v for k,v in visible.items() if qualifies(v.get('duration'))}
 allowed={v['id'] for v in visible.values()}
 results=[dict(date=start,opponent=json.loads(names)[1],outcome='win' if mask==1 else 'loss')
          for i,port,start,closed,names,mask in sorted(rows,key=lambda row:(row[2],row[0]),reverse=True)
          if i in allowed]
'''+markers+''' content=encode(visible)''')
 s=s.replace("def publish_listed",'''MIN_SECONDS=600
def qualifies(seconds):
 return type(seconds) is int and seconds>=MIN_SECONDS

def short_replay(z):
 # Prefer the game clock used for the public match list.
 report=z.with_suffix('.json.gz')
 try:
  with gzip.open(report,'rb') as f:seconds=json.loads(f.read(4194304))['duration']
  if type(seconds) is int:return not qualifies(seconds)
 except (OSError,ValueError,TypeError,KeyError,EOFError,zlib.error):pass
 try:
  with zipfile.ZipFile(z) as f:
   files=f.infolist()
   if len(files)!=1 or files[0].file_size>32*M:return False
   return inspect(f.read(files[0]))[1]<MIN_SECONDS*1000
 except Exception:return False # retain the converter's normal error handling

def publish_listed''')
 s=s.replace("def maintain(recover=None):",''' feed=PUBLIC/'results.json'
 data=encode(results)
 if not feed.exists() or feed.read_bytes()!=data:atomic(feed,data)

def maintain(recover=None):''')
 s=s.replace("if not matches(p,db) or view.name not in db:return False","if not matches(p,db):return False\n if view.name not in db and (view.exists() or not short_replay(p)):return False")
 return s
change('rbarchive.py',patch)
change('render5.py',lambda s:s.replace('  if fail.exists()', '  if a.short_replay(z):continue\n  if fail.exists()'))
change('wz-lobby.caddy',lambda s:s.replace(' root * /run/opa-3v3\n rewrite * /results.json',' root * /var/lib/rbarchive/public\n rewrite * /results.json'))
for f in ['rbarchive.py','render5.py','wz-lobby.caddy']:
 print(hashlib.sha256(Path(f).read_bytes()).hexdigest(),f)
 if f.endswith('py'): compile(Path(f+'.next').read_text(),f,'exec')
