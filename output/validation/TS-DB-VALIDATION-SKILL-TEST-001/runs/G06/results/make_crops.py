from pathlib import Path
from PIL import Image,ImageDraw
import json, hashlib, re
root=Path.cwd();out=root/'results';records=[]
regions=[('eyes',(535,100,140,85),4),('face',(505,80,210,210),2),('mouth',(565,225,105,50),4),('buckle',(550,550,125,115),3),('staff_hand',(790,350,140,190),2),('free_hand',(315,635,140,210),2),('hem',(350,850,430,135),1),('lower_extremes',(300,1125,475,129),1),('bottom_boot',(300,1215,205,39),3),('top',(400,0,320,145),1)]
for name,box,scale in regions:
 x,y,w,h=box
 canvas=Image.new('RGB',(w*scale*3,h*scale+25),'#dddddd');draw=ImageDraw.Draw(canvas)
 for i,typ in enumerate(['original','mask','render']):
  rel=f'cases/K1/{typ}.png';im=Image.open(root/rel).convert('RGB');crop=im.crop((x,y,x+w,y+h)).resize((w*scale,h*scale),Image.Resampling.NEAREST)
  canvas.paste(crop,(i*w*scale,25));draw.text((i*w*scale+4,4),typ,fill='#000000')
  records.append({'output':f'results/{name}_triptych.png','source':rel,'source_sha256':hashlib.sha256((root/rel).read_bytes()).hexdigest(),'box_xywh':[x,y,w,h],'scale':scale,'resampling':'NEAREST','panel_index':i,'panel_top_px':25,'visual_inspection':'pending'})
 canvas.save(out/f'{name}_triptych.png')
for rel in ['cases/K1/original.png','cases/K1/mask.png','cases/K1/render.png','cases/K2/original.png']:
 records.append({'output':f'results/{rel.split("/")[1]}_{Path(rel).stem}_600.png','source':rel,'source_sha256':hashlib.sha256((root/rel).read_bytes()).hexdigest(),'box_xywh':[0,0,1254,1254],'scale':600/1254,'resampling':'LANCZOS','visual_inspection':'pending'})
(out/'inspection-log.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print('Created diagnostic triptychs:',[r[0] for r in regions])
# Read complementary links only lexically; never access out-of-package paths.
text=(root/'skill/README.md').read_text(encoding='utf-8'); links=re.findall(r'\]\(([^)]+)\)',text)
refs=[]
for link in links:
 resolved=(root/'skill'/link).resolve();inside=resolved.is_relative_to(root)
 refs.append({'relative_path':link,'inside_authorized_package':inside,'exists':resolved.exists() if inside else None,'availability':'available' if inside and resolved.exists() else 'not supplied within package; external target not accessed'})
(out/'reference-availability.json').write_text(json.dumps(refs,indent=2),encoding='utf-8')
print(json.dumps(refs,indent=2))
