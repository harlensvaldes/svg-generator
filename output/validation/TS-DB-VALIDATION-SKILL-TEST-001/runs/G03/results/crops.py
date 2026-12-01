import json,struct,ast,array,collections
from pathlib import Path
from PIL import Image,ImageDraw
base=Path.cwd();out=base/'results';log=json.loads((out/'inspection-log.json').read_text());data=json.loads((out/'technical-checks.json').read_text())
for case in ['K1','K2']:
 p=base/'cases'/case;c=data['cases'][case]
 for pref in ['source','vector']:
  a=Image.open(p/f'{pref}-protected.png').convert('L');b=Image.open(p/f'{pref}-editable.png').convert('L');c[pref+'_mask_convention']={'selected':0,'unselected':255,'basis':'black selected pixels count matches region JSON totals'};c[pref+'_actual_overlap']=sum(x==0 and y==0 for x,y in zip(a.getdata(),b.getdata()));c[pref+'_actual_protected_count']=sum(x==0 for x in a.getdata());c[pref+'_actual_editable_count']=sum(x==0 for x in b.getdata())
for case,tag,box,factor in [('K1','eyes',(760,115,270,180),3),('K1','body-spots',(190,490,540,470),1),('K1','solid-vs-hollow',(625,600,90,160),4)]:
 p=base/'cases'/case;x,y,w,h=box;sheet=Image.new('RGB',(round(w*factor)*3,round(h*factor)+30),'#dddddd');draw=ImageDraw.Draw(sheet)
 for idx,name in enumerate(['original.png','mask.png','render.png']):
  im=Image.open(p/name).convert('RGB').crop((x,y,x+w,y+h)).resize((round(w*factor),round(h*factor)),Image.Resampling.NEAREST);sheet.paste(im,(idx*im.width,30));draw.text((idx*im.width+3,5),name,fill='black');log.append({'output':f'{case}-{tag}.png','source':f'cases/{case}/{name}','source_sha256':data['hashes'][f'cases/{case}/{name}']['sha256'],'box_xywh':box,'scale':factor,'resampling':'Pillow NEAREST','panel_offset':[idx*im.width,30]})
 sheet.save(out/f'{case}-{tag}.png')
samples={}
for case,points in {'K1':{'solid_body_spot':(680,710),'hollow_body_spot':(650,640),'solid_neck_spot':(758,427),'solid_pupil':(842,214)},'K2':{}}.items():
 p=base/'cases'/case;samples[case]={};arrays={}
 for pref in ['source','vector']:
  with open(p/f'{pref}-labels.npy','rb') as f:f.read(8);n=struct.unpack('<H',f.read(2))[0];header=ast.literal_eval(f.read(n).decode());arr=array.array('I');arr.frombytes(f.read());arrays[pref]=arr
 for label,(x,y) in points.items():
  samples[case][label]={'xy':[x,y],'original_rgb':Image.open(p/'original.png').getpixel((x,y))}
  for pref,arr in arrays.items():samples[case][label][pref+'_label']=arr[y*1254+x];samples[case][label][pref+'_editable_pixel']=Image.open(p/f'{pref}-editable.png').getpixel((x,y))
data['region_samples']=samples
(out/'technical-checks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf-8');(out/'inspection-log.json').write_text(json.dumps(log,indent=2),'utf-8');print(json.dumps({'samples':samples,'counts':{k:{x:y for x,y in v.items() if 'actual' in x or 'convention' in x} for k,v in data['cases'].items()}},indent=2))
