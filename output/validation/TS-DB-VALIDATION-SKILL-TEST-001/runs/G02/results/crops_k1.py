from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib
r=Path.cwd();o=r/'results';log=json.loads((o/'inspection-log.json').read_text('utf-8'))
regions={'K1':{'face':(820,160,310,210),'mouth':(900,300,230,285),'paws':(535,1060,240,180),'tail':(65,380,225,250)}}
for case,regs in regions.items():
 for region,box in regs.items():
  x,y,w,h=box;sheet=Image.new('RGB',(w*2*3,h*2+30),'white');draw=ImageDraw.Draw(sheet)
  for i,name in enumerate(['original','mask','render']):
   src=r/'cases'/case/(name+'.png');im=Image.open(src).convert('RGB');crop=im.crop((x,y,x+w,y+h)).resize((w*2,h*2),Image.Resampling.NEAREST)
   sheet.paste(crop,(i*w*2,30));draw.text((i*w*2+5,5),name,fill='black')
   log.append({'id':case+'_'+region+'_'+name,'source':str(src.relative_to(r)).replace('\\','/'),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'box_xywh':list(box),'output':case+'_'+region+'_triptych_2x.png','panel':i,'scale':2,'resampling':'Pillow NEAREST','seen':False})
  sheet.save(o/(case+'_'+region+'_triptych_2x.png'))
(o/'inspection-log.json').write_text(json.dumps(log,indent=2),'utf-8')
