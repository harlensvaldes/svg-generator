import json,hashlib,collections,importlib.util
from pathlib import Path
from PIL import Image,ImageDraw
root=Path.cwd(); out=root/'results'; sources=['original','mask','render']; boxes={'face':(520,65,170,215),'eyes':(545,100,115,80),'grip-staff':(780,350,150,220),'free-hand':(305,625,150,225),'belt':(550,550,130,125),'hem':(365,855,410,150),'bottom-extreme':(295,1155,225,99),'crown':(410,0,275,100)}
records=[]
for region,(x,y,w,h) in boxes.items():
 factor=3 if region in ['eyes','bottom-extreme'] else 2 if region!='hem' else 1
 sheet=Image.new('RGB',(3*w*factor,h*factor+28),'#dddddd'); draw=ImageDraw.Draw(sheet)
 for i,name in enumerate(sources):
  p=root/'cases/K1'/f'{name}.png'; im=Image.open(p).convert('RGB'); crop=im.crop((x,y,x+w,y+h)).resize((w*factor,h*factor),Image.Resampling.NEAREST)
  sheet.paste(crop,(i*w*factor,28)); draw.text((i*w*factor+5,5),name,fill='black')
 filename=f'crop-{region}-original-mask-render.png'; sheet.save(out/filename)
 records.append({'file':filename,'sources':[f'cases/K1/{n}.png' for n in sources],'box_xywh':[x,y,w,h],'factor':factor,'resampling':'NEAREST','arrangement':'original | mask | archived render, 28px label band','coordinate_transform':'identity; all source images and SVG viewBox 1254x1254'})
(out/'crop-registry.json').write_text(json.dumps(records,indent=2),'utf-8')
orig=Image.open(root/'cases/K1/original.png').convert('RGB'); counts=collections.Counter(orig.getdata())
samples={f'{x},{y}':list(orig.getpixel((x,y))) for x,y in [(0,0),(100,100),(585,145),(626,145),(600,350),(950,400),(400,1253)]}
widths=[]
meta=json.loads((out/'measurements.json').read_text('utf-8'))
for attr in meta['svg']['style_attributes']:
 if attr['attribute']=='stroke-width': widths.extend([float(attr['value'])]*attr['count'])
print(json.dumps({'exact_magenta':counts[(255,0,255)],'exact_white':counts[(255,255,255)],'samples':samples,'stroke_width_minmax':[min(widths),max(widths)],'possible_render_libraries':{n:bool(importlib.util.find_spec(n)) for n in ['cairosvg','cairo','reportlab','svglib']},'crops':records},indent=2))
(out/'additional-measurements.json').write_text(json.dumps({'exact_magenta':counts[(255,0,255)],'exact_white':counts[(255,255,255)],'samples':samples,'stroke_width_minmax':[min(widths),max(widths)]},indent=2),'utf-8')
