"""Local optional renderer bridge; no generation, no network resources fetched."""
from pathlib import Path
from http.server import HTTPServer,SimpleHTTPRequestHandler
import os,json,base64,io
from PIL import Image
C=Path(__file__).resolve().parents[1];os.chdir(C)
jobs=json.loads((C/'render-jobs.json').read_text());allowed={j['target']:(j['width'],j['height']) for j in jobs}
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_POST(self):
  try:
   d=json.loads(self.rfile.read(int(self.headers['Content-Length'])));rel=d['path'];assert rel in allowed
   p=(C/rel).resolve();assert C in p.parents
   im=Image.open(io.BytesIO(base64.b64decode(d['data']))).convert('RGBA');assert im.size==allowed[rel]
   assert im.getchannel('A').getextrema()==(255,255)
   im.convert('RGB').save(p,format='PNG');self.send_response(200);self.end_headers();self.wfile.write(b'ok')
  except Exception as ex:self.send_error(400,str(ex))
print('Local raster bridge http://127.0.0.1:8771; Ctrl+C to stop',flush=True)
HTTPServer(('127.0.0.1',8771),Handler).serve_forever()
