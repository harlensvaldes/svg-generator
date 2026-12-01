import json,array,struct,collections
from pathlib import Path
from PIL import Image
out=Path('results');data=json.loads((out/'technical-checks.json').read_text());p=Path('cases/K1');im=Image.open(p/'mask.png').convert('L');pix=im.load();orig=Image.open(p/'original.png');found=[]
points=[('oreja izquierda superior',668,141),('oreja izquierda inferior',625,217),('oreja derecha',1044,145),('mejilla',779,274),('cuello',758,427),('flanco posterior',278,668),('flanco anterior',679,714),('pata delantera próxima',618,835),('pata trasera',220,898),('pata delantera lejana',793,954)]
for i,(name,x,y) in enumerate(points,1):
 comp={(x,y)};queue=collections.deque([(x,y)])
 while queue:
  xx,yy=queue.popleft()
  for nx,ny in [(xx-1,yy),(xx+1,yy),(xx,yy-1),(xx,yy+1)]:
   if 0<=nx<1254 and 0<=ny<1254 and (nx,ny) not in comp and pix[nx,ny]==0:comp.add((nx,ny));queue.append((nx,ny))
 x0=min(z[0] for z in comp)-1;y0=min(z[1] for z in comp)-1;x1=max(z[0] for z in comp)+2;y1=max(z[1] for z in comp)+2
 bg={(x0,y0)};queue=collections.deque(bg)
 while queue:
  xx,yy=queue.popleft()
  for nx,ny in [(xx-1,yy),(xx+1,yy),(xx,yy-1),(xx,yy+1)]:
   if x0<=nx<x1 and y0<=ny<y1 and (nx,ny) not in comp and (nx,ny) not in bg:bg.add((nx,ny));queue.append((nx,ny))
 holes=(x1-x0)*(y1-y0)-len(bg)-len(comp)
 found.append({'id':f'K1-SP{i:02d}','location':name,'sample_xy':[x,y],'original_rgb':orig.getpixel((x,y)),'mask_ink_component_bbox_xywh':[x0+1,y0+1,x1-x0-2,y1-y0-2],'mask_ink_component_pixels':len(comp),'mask_white_hole_pixels':holes})
data['K1_spots']=found;(out/'technical-checks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf-8');print(json.dumps(found,ensure_ascii=False,indent=2))
