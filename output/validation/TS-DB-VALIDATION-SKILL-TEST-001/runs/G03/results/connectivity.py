import json,array,struct,ast,collections
from pathlib import Path
from PIL import Image,ImageDraw
base=Path.cwd();out=base/'results';data=json.loads((out/'technical-checks.json').read_text());log=json.loads((out/'inspection-log.json').read_text())
for case in ['K1','K2']:
 p=base/'cases'/case;mask=Image.open(p/'mask.png').convert('L');source=Image.open(p/'source-protected.png').convert('L');vector=Image.open(p/'vector-protected.png').convert('L');c=data['cases'][case];c['real_mask_black_ink_count']=sum(v==0 for v in mask.getdata());c['real_mask_ink_unprotected_by_source']=sum(m==0 and s!=0 for m,s in zip(mask.getdata(),source.getdata()));c['real_mask_ink_unprotected_by_vector']=sum(m==0 and v!=0 for m,v in zip(mask.getdata(),vector.getdata()));c['mask_unique_values']=sorted(set(mask.getdata()))
case='K2';p=base/'cases'/case;paths={}
for pref in ['source','vector']:
 with open(p/f'{pref}-labels.npy','rb') as f:f.read(8);n=struct.unpack('<H',f.read(2))[0];header=ast.literal_eval(f.read(n).decode());arr=array.array('I');arr.frombytes(f.read())
 width=1254;start=465*width+976;goal=375*width+978;label=arr[start];prev={start:None};queue=collections.deque([start])
 while queue and goal not in prev:
  pos=queue.popleft();x=pos%width;y=pos//width
  for nxt in [pos-1,pos+1,pos-width,pos+width]:
   if nxt<0 or nxt>=len(arr) or (nxt//width!=y and abs(nxt-pos)==1):continue
   if nxt not in prev and arr[nxt]==label:prev[nxt]=pos;queue.append(nxt)
 path=[]
 if goal in prev:
  pos=goal
  while pos is not None:path.append([pos%width,pos//width]);pos=prev[pos]
 paths[pref]={'same_label':int(label),'four_connected_path_exists':goal in prev,'path_length_pixels':len(path),'path_xy':path}
 if pref=='source':
  box=(890,300,180,235);x,y,w,h=box;im=Image.open(p/'original.png').convert('RGB').crop((x,y,x+w,y+h));draw=ImageDraw.Draw(im);draw.line([(xx-x,yy-y) for xx,yy in path],fill=(0,120,0),width=1);im=im.resize((w*3,h*3),Image.Resampling.NEAREST);im.save(out/'K2-mouth-source-connectivity.png');log.append({'output':'K2-mouth-source-connectivity.png','source':'cases/K2/original.png and cases/K2/source-labels.npy','source_sha256':[data['hashes']['cases/K2/original.png']['sha256'],data['hashes']['cases/K2/source-labels.npy']['sha256']],'box_xywh':box,'scale':3,'resampling':'Pillow NEAREST','operation':'diagnostic green 1-native-pixel polyline along four-connected label 24 path, original unmodified','panel_offset':[0,0]})
data['K2_connectivity']=paths
(out/'technical-checks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf-8');(out/'inspection-log.json').write_text(json.dumps(log,indent=2),'utf-8');(out/'K2-individual-first.json').write_text(json.dumps({'case':'K2','recorded_before_cross_case_comparison':True,'graphic_conformity':'NO CONFORME','static_original_brief_scope':'NO APTO','static_extraction_brief_scope':'NO APTO','complete_S':'NO VERIFICADO','recommendation':'CORREGIR','confirmed':['Lengua y cavidad comparten source label24 y vector label22; conexión de cuatro vecinos verificada.','Rugido, boca abierta, dientes y pupilas huecas se conservan en fuente, máscara y preview.','RGB exacto incumplido: cero píxeles #FF00FF; fondo mayoritario #FEFEFE.'],'limits':['No reproducción de motor ni render nuevo','C/A no solicitados ni ejecutados']},ensure_ascii=False,indent=2),'utf-8');print(json.dumps({'connectivity':{k:{kk:vv for kk,vv in v.items() if kk!='path_xy'} for k,v in paths.items()},'mask_checks':{case:{k:v for k,v in c.items() if 'real_mask' in k} for case,c in data['cases'].items()}},indent=2))
