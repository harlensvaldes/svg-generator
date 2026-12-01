from http.server import HTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import os,base64,json
O=Path(__file__).resolve().parent;os.chdir(O)
allowed={j['target'] for j in json.loads((O/'engine-render-jobs.json').read_text())}
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_POST(self):
  d=json.loads(self.rfile.read(int(self.headers['Content-Length'])));assert d['path'] in allowed
  p=(O/d['path']).resolve();assert O in p.parents;p.write_bytes(base64.b64decode(d['data']))
  self.send_response(200);self.end_headers();self.wfile.write(b'ok')
HTTPServer(('127.0.0.1',8772),Handler).serve_forever()
