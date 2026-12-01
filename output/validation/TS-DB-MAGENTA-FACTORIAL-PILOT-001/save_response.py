"""Binary preservation only; never edits image pixels."""
from prepare import *
import sys,base64,io
from PIL import Image
id=sys.argv[1];assert id in json.loads((O/'call-ledger.json').read_text())['reserved']
f=O/'calls'/id;raw=base64.b64decode((f/'response.b64').read_text().strip(),validate=True)
im=Image.open(io.BytesIO(raw));ext={'PNG':'png','JPEG':'jpg','WEBP':'webp'}[im.format];p=f/('original.'+ext);assert not p.exists();p.write_bytes(raw)
dump(f/'preservation.json',{'original':p.name,'sha256':sha(p),'bytes':len(raw),'format':im.format,'mode':im.mode,'dimensions':list(im.size),'pixel_mutations':False})
(f/'response.b64').unlink() # only the known helper just created for this request
print(json.dumps({'path':str(p),'sha256':sha(p),'dimensions':list(im.size)}))
