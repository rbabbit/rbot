import json
import os
import pwd
import queue
import socket
import struct
import threading
import time
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from socketserver import UnixStreamServer

ROOT = Path(__file__).parent / 'panel'
FILES = {'/lobby': ('index.html', 'text/html'), '/lobby/': ('index.html','text/html'),
         '/lobby/style.css': ('style.css','text/css'), '/lobby/app.js': ('app.js','text/javascript'),
         '/lobby/maps.json': ('maps.json','application/json')}


class Request:
    def __init__(self, page=0, data=None):
        self.page, self.data = page, data
        self.reply = queue.Queue(1)
        self.until = time.monotonic()+4

    def dispatch(self, pool):
        try:
            if self.until < time.monotonic() or pool.stopping:
                return self.reply.put((503, {}))
            if self.data:
                if self.data['version'] != pool.revision:
                    return self.reply.put((409, {}))
                pool.control(self.data['action'], self.data['key'], self.data.get('style','original-repair'), self.data.get('botVersion'))
            self.reply.put((200, pool.dashboard(self.page)))
        except BlockingIOError:
            self.reply.put((409, {}))
        except Exception:
            self.reply.put((503, {}))
            print('Dashboard request failed')


class Handler(BaseHTTPRequestHandler):
    timeout = 5
    def log_message(self, *args):
        pass

    def respond(self, code, value, mime='application/json'):
        body = value if isinstance(value, bytes) else json.dumps(value).encode()
        self.send_response(code)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Cache-Control','private, no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def query(self, req):
        self.server.events.put(req)
        try:
            self.respond(*req.reply.get(timeout=5))
        except queue.Empty:
            self.respond(503, {})

    def do_GET(self):
        if self.path in FILES:
            name, mime = FILES[self.path]
            return self.respond(200, (ROOT / name).read_bytes(), mime)
        path, _, page = self.path.partition('?page=')
        if path == '/lobby/status' and (not page or (page.isdigit() and page.isascii() and len(page)<=7)):
            return self.query(Request(int(page or 0)))
        self.respond(404, {})

    def do_POST(self):
        if (self.path != '/lobby/control' or self.headers.get('Origin') != 'https://wz2100.uk'
                or self.headers.get('X-Lobby-Control') != '1'
                or self.headers.get('Content-Type') != 'application/json'
                or 'Transfer-Encoding' in self.headers):
            return self.respond(403, {})
        try:
            length = int(self.headers.get('Content-Length','0'))
            if not 0 < length <= 512:
                raise ValueError()
            data = json.loads(self.rfile.read(length))
            if (not isinstance(data, dict) or (data.get('action')!='join' and data.get('key') not in ('opa','rb','rbot')) or not isinstance(data.get('key'),str)
                    or data.get('style','original-repair') not in ('original','original-repair','gatehold','vtol')
                    or data.get('action') not in ('host','stop','kill','join','leave','scan')
                    or (data.get('botVersion') is not None and not isinstance(data.get('botVersion'), str))
                    or not isinstance(data.get('version'), str)
                    or (data['action']=='kill' and data.get('confirm') is not True)):
                raise ValueError()
        except (ValueError, RecursionError):
            return self.respond(400, {})
        self.query(Request(data=data))


class Server(UnixStreamServer):
    def verify_request(self, request, address):
        return struct.unpack('3i', request.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))[1] == self.uid


def serve(events):
    path = Path('/run/opa-3v3/panel.sock')
    if path.is_socket():
        path.unlink()
    server = Server(str(path), Handler)
    server.uid = pwd.getpwnam('caddy').pw_uid
    server.events = events
    os.chmod(path, 0o666)
    threading.Thread(target=server.serve_forever,daemon=True).start()
