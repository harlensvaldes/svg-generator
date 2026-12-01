from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import json
O=Path(__file__).parent;R=Path.cwd();entries=json.loads((O/'final-inputs.json').read_text());conf=json.loads((R/'output/validation/TS-DB-EXTRACTION-001/configuration.json').read_text())
for n in (1,2):
 board=Image.new('RGB',(1350,1440),'white');d=ImageDraw.Draw(board)
 for row,e in enumerate(conf['inputs'][(n-1)*3:n*3]):
  for col,v in enumerate(['baseline','basic','advanced']):
   p=Path(e['path']) if v=='baseline' else next((Path(x['path']) for x in entries if x['id']==e['id'] and x['variant']==v),None)
   d.text((col*450+10,row*480+5),e['id']+' '+v,fill='black')
   if p:
    im=ImageOps.contain(Image.open(p).convert('RGB'),(450,450));board.paste(im,(450*col,480*row+30))
   else:d.text((col*450+10,row*480+150),'BLOQUEADO - SIN IMAGEN',fill='black')
 board.save(O/'inspection'/f'comparison-{n}.png')
