from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import json
O=Path(__file__).parent
entries=json.loads((O/'final-inputs.json').read_text())
boards=O/'inspection';boards.mkdir(exist_ok=True)
for e in entries:
 f=O/'technical'/e['id']/e['variant']
 images=[Path(e['path']),f/'run-1/ink-mask.png',f/'svg-preview.png']
 if not all(p.exists() for p in images):continue
 board=Image.new('RGB',(1800,630),'white');d=ImageDraw.Draw(board)
 detail=Image.new('RGB',(1800,630),'white');dd=ImageDraw.Draw(detail)
 for i,(p,title) in enumerate(zip(images,['Original','Mascara real','SVG Chrome'])):
  im=Image.open(p).convert('RGB'); thumb=ImageOps.contain(im,(600,600))
  board.paste(thumb,(600*i,30));d.text((600*i+10,5),title,fill='black')
  # Upper central anatomy; diagnostic crop only, not a replacement original.
  w,h=im.size; crop=im.crop((int(w*.22),0,int(w*.82),int(h*.6)))
  crop.thumbnail((600,600));detail.paste(crop,(600*i,30));dd.text((600*i+10,5),title+' detalle superior',fill='black')
 board.save(boards/(e['id']+'-'+e['variant']+'.png'))
 detail.save(boards/(e['id']+'-'+e['variant']+'-detail.png'))
