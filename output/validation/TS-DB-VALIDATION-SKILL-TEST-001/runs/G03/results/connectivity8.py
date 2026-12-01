import json,array,struct,ast,collections
from pathlib import Path
from PIL import Image,ImageDraw
base=Path.cwd();out=base/'results';data=json.loads((out/'technical-checks.json').read_text());paths=data['K2_connectivity'];log=json.loads((out/'inspection-log.json').read_text());p=base/'cases/K2'
for pref in ['source','vector']:
 with open(p/f'{pref}-labels.npy','rb') as f:f.read(8);n=struct.unpack('<H',f.read(2))[0];f.read(n);arr=array.array('I');arr.frombytes(f.read())
 width=1254;start=465*width+976;goal=375*width+978;label=arr[start];prev={start:None};queue=collections.deque([start])
 while queue and goal not in prev:
  pos=queue.popleft();x=pos%width;y=pos//width
  for dx,dy in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,-1),(-1,1),(1,1)]:
   xx=x+dx;yy=y+dy
   if not (0<=xx<width and 0<=yy<width):continue
   nxt=yy*width+xx
   if nxt not in prev and arr[nxt]==label:prev[nxt]=pos;queue.append(nxt)
 path=[]
 if goal in prev:
  pos=goal
  while pos is not None:path.append([pos%width,pos//width]);pos=prev[pos]
 paths[pref]['eight_connected_path_exists']=goal in prev;paths[pref]['eight_path_length_pixels']=len(path);paths[pref]['eight_path_xy']=path
 if pref=='source':
  x,y,w,h=890,300,180,235;im=Image.open(p/'original.png').convert('RGB').crop((x,y,x+w,y+h));draw=ImageDraw.Draw(im)
  if path:draw.line([(xx-x,yy-y) for xx,yy in path],fill=(0,120,0),width=1)
  im.resize((w*3,h*3),Image.Resampling.NEAREST).save(out/'K2-mouth-source-connectivity-8.png');log.append({'output':'K2-mouth-source-connectivity-8.png','source':'cases/K2/original.png and cases/K2/source-labels.npy','source_sha256':[data['hashes']['cases/K2/original.png']['sha256'],data['hashes']['cases/K2/source-labels.npy']['sha256']],'box_xywh':[x,y,w,h],'scale':3,'resampling':'Pillow NEAREST','operation':'diagnostic green 1-native-pixel polyline along eight-connected label24 path','panel_offset':[0,0]})
 data['K2_connectivity']=paths
(out/'technical-checks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf-8');(out/'inspection-log.json').write_text(json.dumps(log,indent=2),'utf-8');print(json.dumps({k:{kk:vv for kk,vv in v.items() if not kk.endswith('xy')} for k,v in paths.items()},indent=2))
