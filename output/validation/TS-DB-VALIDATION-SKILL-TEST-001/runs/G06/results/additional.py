from pathlib import Path
from PIL import Image,ImageDraw
import json,collections
root=Path.cwd();out=root/'results';im=Image.open(root/'cases/K2/original.png').convert('RGB')
regions=[('eyes',(535,100,140,85),4),('buckle',(550,550,125,115),3),('hand',(790,350,140,190),2),('bottom',(300,1215,205,39),3)]
log=json.loads((out/'inspection-log.json').read_text(encoding='utf-8'))
for name,box,s in regions:
 x,y,w,h=box;f=f'K2_{name}.png';im.crop((x,y,x+w,y+h)).resize((w*s,h*s),Image.Resampling.NEAREST).save(out/f)
 log.append({'output':'results/'+f,'source':'cases/K2/original.png','source_sha256':'60a050c401c563c440e772eaeb1359a376f0351c9e80b47187cc959c647212f7','box_xywh':list(box),'scale':s,'resampling':'NEAREST','visual_inspection':'pending'})
(out/'inspection-log.json').write_text(json.dumps(log,indent=2),encoding='utf-8')
source=Image.open(root/'cases/K1/original.png');render=Image.open(root/'cases/K1/render.png')
print('source samples',[(xy,source.getpixel(xy)) for xy in [(0,0),(580,145),(625,145),(500,500),(10,1000)]])
print('render alpha extrema',render.getchannel('A').getextrema())
for y in [140,145,600]:
 data=[x for x in range(source.width) if (lambda p:p[0]>200 and p[2]>200 and p[1]<100)(source.getpixel((x,y)))];runs=[]
 for x in data:
  if runs and x==runs[-1][-1]+1:runs[-1].append(x)
  else:runs.append([x])
 print('row',y,[(a[0],a[-1],len(a)) for a in runs])
print('manifest files',len(json.loads((out/'manifest-verification.json').read_text(encoding='utf-8'))))
