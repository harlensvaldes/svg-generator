import json,collections
from pathlib import Path
from PIL import Image,ImageDraw
out=Path('results');data=json.loads((out/'technical-checks.json').read_text());p=Path('cases/K2');result={};pathdraw=[]
for name,white in [('mask.png',True),('source-protected.png',True),('source-editable.png',False),('render.png',True)]:
 im=Image.open(p/name).convert('L');pix=im.load();start=(976,465);goal=(978,375);queue=collections.deque([start]);prev={start:None}
 while queue and goal not in prev:
  x,y=queue.popleft()
  for xx,yy in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
   if not (890<=xx<1070 and 300<=yy<535) or (xx,yy) in prev:continue
   allowed=pix[xx,yy]>127 if white else pix[xx,yy]<128
   if allowed:prev[(xx,yy)]=(x,y);queue.append((xx,yy))
 path=[]
 if goal in prev:
  node=goal
  while node is not None:path.append(node);node=prev[node]
 result[name]={'four_connected':goal in prev,'threshold':'>127' if white else '<128','path_length':len(path),'start':start,'goal':goal,'ROI_xywh':[890,300,180,235]}
 if name=='mask.png':pathdraw=path
im=Image.open(p/'original.png').convert('RGB').crop((890,300,1070,535));draw=ImageDraw.Draw(im)
if pathdraw:draw.line([(x-890,y-300) for x,y in pathdraw],fill=(0,120,0),width=1)
im.resize((540,705),Image.Resampling.NEAREST).save(out/'K2-mouth-real-mask-connectivity.png');data['K2_connectivity_real_pixels']=result;(out/'technical-checks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf-8');print(json.dumps(result,indent=2))
