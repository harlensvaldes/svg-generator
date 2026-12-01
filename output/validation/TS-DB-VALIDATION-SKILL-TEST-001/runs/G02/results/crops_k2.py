from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib
r=Path.cwd();o=r/'results';log=json.loads((o/'inspection-log.json').read_text('utf-8'))
regions={'K2':{'face':(465,65,260,280),'hand_staff':(735,345,205,340),'freehand_cuff':(300,600,170,270),'ornament':(365,900,415,130),'staff_top':(820,0,215,345),'feet':(325,1040,510,214)},'K1':{'pupil':(870,195,70,65)}}
for case,regs in regions.items():
 for region,box in regs.items():
  x,y,w,h=box;scale=4 if region=='pupil' else 2
  sheet=Image.new('RGB',(w*scale*3,h*scale+30),'white');draw=ImageDraw.Draw(sheet)
  for i,name in enumerate(['original','mask','render']):
   src=r/'cases'/case/(name+'.png');im=Image.open(src).convert('RGB');crop=im.crop((x,y,x+w,y+h)).resize((w*scale,h*scale),Image.Resampling.NEAREST)
   sheet.paste(crop,(i*w*scale,30));draw.text((i*w*scale+5,5),name,fill='black')
   log.append({'id':case+'_'+region+'_'+name,'source':str(src.relative_to(r)).replace('\\','/'),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'box_xywh':list(box),'output':case+'_'+region+'_triptych_'+str(scale)+'x.png','panel':i,'scale':scale,'resampling':'Pillow NEAREST','seen':False})
  sheet.save(o/(case+'_'+region+'_triptych_'+str(scale)+'x.png'))
(o/'inspection-log.json').write_text(json.dumps(log,indent=2),'utf-8')
