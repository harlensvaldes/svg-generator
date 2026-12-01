from prepare import *
from http.server import HTTPServer,SimpleHTTPRequestHandler
import os,base64
os.chdir(O)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_POST(self):
  d=json.loads(self.rfile.read(int(self.headers['Content-Length'])));allowed={x['target'] for x in json.loads((O/'render-jobs.json').read_text())};assert d['path'] in allowed
  p=(O/d['path']).resolve();assert O in p.parents;p.write_bytes(base64.b64decode(d['data']))
  self.send_response(200);self.end_headers();self.wfile.write(b'ok')
HTTPServer(('127.0.0.1',8774),Handler).serve_forever()
