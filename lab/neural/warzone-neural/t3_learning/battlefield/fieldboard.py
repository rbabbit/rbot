import http.server,threading,json,shutil,re
from pathlib import Path
from urllib.parse import urlsplit

class Board:
    def __init__(self,root,total,width):
        self.root=root
        self.total=total
        self.width=width
        self.cond=threading.Condition()
        self.revision=0
        self.active={}
        self.records=[]
        self.links={}
        self.phase='Waiting for the previous 500 games'
        self.notified=False
    def change(self):
        self.revision+=1
        self.cond.notify_all()
        if not self.notified and (sum(a['state']=='Playing' for a in self.active.values())==self.width or self.phase.startswith('Stopped')):
            self.notified=True
            print('Startup',self.phase,'slots',len(self.active),'playing',sum(a['state']=='Playing' for a in self.active.values()),flush=True)
    def snapshot(self):
        with self.cond:
            return json.dumps(dict(phase=self.phase,total=self.total,width=self.width,
                active=list(self.active.values()),results=self.records),separators=(',',':')).encode()
    def status(self,msg):
        with self.cond:
            self.phase=msg
            self.change()
    def restore(self,records):
        with self.cond:
            for row in records:self._record(row)
            self.phase='Running'
            self.change()
    def begin(self,num,mix):
        with self.cond:
            choice=json.loads((self.root/f'match{num:03d}'/'selection.json').read_text())
            plan=choice['ranked'][choice.get('index',0)]['plan']
            self.active[num]=dict(num=num,mix=mix,layout=plan['layoutId'],state='Loading',seconds=0)
            self.change()
    def update(self,num,**values):
        with self.cond:
            self.active[num].update(values)
            self.change()
    def _record(self,r):
        self.records.append(dict(num=r['num'],mix=r['plan']['mix'],seconds=r['seconds'],outcome=r['outcome'],
              kills=r['score']['kills'],lost=r['score']['droidsLost'],learned=r['learned'],layout=r['plan']['layoutId'],
              built=r.get('battlefield',{}).get('completed',{})))
        job=Path(r['job']).resolve()
        if job.parent==Path('C:/llama/wz-runs').resolve() and re.fullmatch('external-[0-9a-f]{32}',job.name):
            self.links[r['num']]=job/'match.wzrp'
    def finish(self,row):
        with self.cond:
            self.active.pop(row['num'])
            self._record(row)
            self.change()
    def server(self):
        board=self
        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def headers_for(self,mime,size=None):
                self.send_response(200)
                self.send_header('Content-Type',mime)
                self.send_header('Cache-Control','no-store')
                self.send_header('X-Content-Type-Options','nosniff')
                if size is not None:self.send_header('Content-Length',str(size))
            def do_GET(self):
                try:self.send_page()
                except (ConnectionError,TimeoutError):pass
            def send_page(self):
                if self.headers.get('Host','').split(':')[0] not in ('127.0.0.1','localhost'):
                    return self.send_error(403)
                path=urlsplit(self.path).path
                if path=='/events':
                    self.headers_for('text/event-stream')
                    self.end_headers()
                    last=-1
                    while True:
                        with board.cond:
                            board.cond.wait_for(lambda:board.revision!=last,timeout=25)
                            if last==board.revision:msg=b': heartbeat\n\n'
                            else:
                                last=board.revision
                                msg=b'data: '+board.snapshot()+b'\n\n'
                        self.wfile.write(msg)
                        self.wfile.flush()
                elif path in ('/','/state'):
                    body=board.snapshot() if path=='/state' else Path(__file__).with_name('series.html').read_bytes()
                    self.headers_for('application/json' if path=='/state' else 'text/html; charset=utf-8',len(body))
                    self.end_headers()
                    self.wfile.write(body)
                elif re.fullmatch('/replay/[0-9]{1,4}',path):
                    n=int(path.split('/')[-1])
                    f=board.links.get(n)
                    if not f or not f.is_file():return self.send_error(404)
                    self.headers_for('application/octet-stream',f.stat().st_size)
                    self.send_header('Content-Disposition',f'attachment; filename="T3-Field-BFC-{n:03d}.wzrp"')
                    self.end_headers()
                    with f.open('rb') as stream:shutil.copyfileobj(stream,self.wfile)
                else:self.send_error(404)
        return http.server.ThreadingHTTPServer(('127.0.0.1',11633),Handler)
