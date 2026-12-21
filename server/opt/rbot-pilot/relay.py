from http.server import HTTPServer,BaseHTTPRequestHandler
from time import monotonic as now
from pathlib import Path
import json,secrets,re,os
token=Path(os.environ.get("PILOT_KEY","/etc/rbot-pilot/key")).read_text().strip()
state=dict(note="Start RBot Pilot on your PC.",phase="offline",rows=[],version="")
last=-1000
pending=None
until=0
class Handler(BaseHTTPRequestHandler):
 timeout=4
 def log_message(self,*a):pass
 def reply(self,code,data):
  b=json.dumps(data,separators=(',',':')).encode()
  self.send_response(code); self.send_header("Content-Type","application/json")
  self.send_header("Cache-Control","private,no-store")
  self.send_header("Content-Length",str(len(b))); self.end_headers();self.wfile.write(b)
 def do_GET(self):
  if self.path!='/lobby/pilot':return self.reply(404,{})
  if now()-last>16:return self.reply(200,dict(phase='offline',note='Start RBot Pilot on your PC.',rows=[],version=''))
  self.reply(200,dict(state,pending=bool(pending and now()<until)))
 def do_POST(self):
  global last,state,pending,until
  try:
   sync=self.path=='/_rbot-sync'
   if sync:
    if not secrets.compare_digest(self.headers.get('X-Pilot-Key',''),token):return self.reply(403,{})
   elif self.path!='/lobby/pilot' or self.headers.get('Origin')!='https://wz2100.uk' or self.headers.get('X-Lobby-Control')!='1':return self.reply(403,{})
   n=int(self.headers.get('Content-Length',0))
   if not 0<n<=(800000 if sync else 512) or self.headers.get('Transfer-Encoding') or self.headers.get('Content-Type')!='application/json':raise ValueError
   d=json.loads(self.rfile.read(n))
   if type(d)!=dict:raise ValueError
   if sync:
    if 'phase' in d:
     if d['phase'] not in ('idle','scanning','joining','playing','paused','offline'):raise ValueError
     if type(d['rows'])!=list or len(d['rows'])>65:raise ValueError
     for row in d['rows']:
      if not re.fullmatch('[a-f0-9]{16}',row['id']) or not re.fullmatch('[a-zA-Z0-9+/=]{1,24000}',row['pic']):raise ValueError
     state={k:d[k] for k in ('phase','rows','version','note')}
    last=now()
    action=pending if now()<until else None
    pending=None
    return self.reply(200,action or {})
   a=d.get('action')
   if now()-last>16 or d.get('version')!=state['version']:return self.reply(409,{})
   if a!='pause' and pending and now()<until:return self.reply(409,{})
   if a=='join':
    if state['phase']!='idle' or not any(r['id']==d.get('id') and not r['reason'] for r in state['rows']):return self.reply(409,{})
   elif a=='scan':
    if state['phase'] not in ('idle','paused'):return self.reply(409,{})
   elif a!='pause':raise ValueError
   pending={'action':a,'id':d.get('id'),'version':state['version']};until=now()+10
   self.reply(202,{'ok':True})
  except (KeyError,ValueError,TypeError,RecursionError):self.reply(400,{})
if __name__=='__main__':HTTPServer(('127.0.0.1',16878),Handler).serve_forever()
