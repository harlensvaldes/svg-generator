from http.server import HTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import os,base64,json
O=Path(__file__).resolve().parent
os.chdir(O)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
 def do_POST(self):
  data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  p=(O/data['path']).resolve()
  assert O in p.parents and p.suffix in ['.png','.json']
  p.write_bytes(base64.b64decode(data['data']))
  self.send_response(200);self.end_headers();self.wfile.write(b'ok')
HTTPServer(('127.0.0.1',8769),Handler).serve_forever()
