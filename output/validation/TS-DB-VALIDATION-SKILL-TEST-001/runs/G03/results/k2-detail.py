import json,struct,array,ast,collections
from pathlib import Path
from PIL import Image,ImageDraw
base=Path.cwd();out=base/'results';log=json.loads((out/'inspection-log.json').read_text());data=json.loads((out/'technical-checks.json').read_text());case='K2';p=base/'cases'/case
for tag,box,factor in [('mouth',(890,300,180,235),3),('eyes',(790,145,210,110),3)]:
 x,y,w,h=box;sheet=Image.new('RGB',(w*factor*3,h*factor+30),'#dddddd');draw=ImageDraw.Draw(sheet)
 for idx,name in enumerate(['original.png','mask.png','render.png']):
  im=Image.open(p/name).convert('RGB').crop((x,y,x+w,y+h)).resize((w*factor,h*factor),Image.Resampling.NEAREST);sheet.paste(im,(idx*im.width,30));draw.text((idx*im.width+3,5),name,fill='black');log.append({'output':f'{case}-{tag}.png','source':f'cases/{case}/{name}','source_sha256':data['hashes'][f'cases/{case}/{name}']['sha256'],'box_xywh':box,'scale':factor,'resampling':'Pillow NEAREST','panel_offset':[idx*im.width,30]})
 sheet.save(out/f'{case}-{tag}.png')
arrays={}
for pref in ['source','vector']:
 with open(p/f'{pref}-labels.npy','rb') as f:f.read(8);n=struct.unpack('<H',f.read(2))[0];header=ast.literal_eval(f.read(n).decode());arr=array.array('I');arr.frombytes(f.read());arrays[pref]=arr
for label,(x,y) in {'tongue':(976,465),'cavity':(978,375),'tongue_upper':(962,430),'pupil_near':(855,224),'pupil_far':(969,195)}.items():
 data['region_samples'][case][label]={'xy':[x,y],'original_rgb':Image.open(p/'original.png').getpixel((x,y))}
 for pref,arr in arrays.items():data['region_samples'][case][label][pref+'_label']=arr[y*1254+x];data['region_samples'][case][label][pref+'_editable_pixel']=Image.open(p/f'{pref}-editable.png').getpixel((x,y))
# Local palette counts in blank background and core ink separate antialiasing edges.
for cas in ['K1','K2']:
 im=Image.open(base/'cases'/cas/'original.png'); areas={'background':[0,0,100,100]}
 areas.update({'spot_core':[672,700,10,10]} if cas=='K1' else {'mane_stroke_core':[795,36,10,5]})
 data['cases'][cas]['local_palette']={}
 for key,(x,y,w,h) in areas.items():
  cs=collections.Counter(im.crop((x,y,x+w,y+h)).getdata());data['cases'][cas]['local_palette'][key]={'box_xywh':[x,y,w,h],'top_rgb_counts':cs.most_common(5)}
(out/'technical-checks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf-8');(out/'inspection-log.json').write_text(json.dumps(log,indent=2),'utf-8');print(json.dumps({'samples':data['region_samples'][case],'palette':{cas:data['cases'][cas]['local_palette'] for cas in ['K1','K2']}},indent=2))
