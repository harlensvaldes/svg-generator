from pathlib import Path
from PIL import Image,ImageChops
from collections import Counter
import json, hashlib, xml.etree.ElementTree as ET, platform
root=Path.cwd(); out=root/'results'; out.mkdir(exist_ok=True)
manifest=json.loads((root/'input-manifest.json').read_text('utf-8'))
checks={p:hashlib.sha256((root/p).read_bytes()).hexdigest()==v for p,v in manifest.items()}
stats={'manifest_matches':checks,'versions':{'python':platform.python_version(),'Pillow':Image.__version__},'cases':{},'views':[]}
regions={'K1':{'face':(520,65,180,180),'hands_belt':(440,370,485,310),'hem':(360,865,430,140),'bottom':(300,1090,560,164)}}
for case in ['K1','K2']:
 d=root/'cases'/case; c={}
 for name in ['original','mask','render']:
  im=Image.open(d/(name+'.png')); rgba=im.convert('RGBA');rgb=im.convert('RGB')
  ink=rgb.convert('L').point(lambda v:255 if v<240 else 0);bbox=ink.getbbox()
  color=Counter(rgb.getdata());alpha=rgba.getchannel('A')
  c[name]={'size':list(im.size),'mode':im.mode,'alpha_minmax':list(alpha.getextrema()),'bbox_luminance_under240':bbox,'top_colors':[{'rgb':list(co),'count':n} for co,n in color.most_common(10)],'unique_colors':len(color)}
  if name=='original':
   x0,y0,x1,y1=bbox;c['margins_luminance_under240']={'left':x0,'top':y0,'right':im.width-x1,'bottom':im.height-y1}
  resized=im.resize((round(im.width*600/im.height),600),Image.Resampling.LANCZOS)
  dst=out/f'{case}-{name}-600.png';resized.save(dst)
  stats['views'].append({'file':dst.name,'source':f'cases/{case}/{name}.png','box':[0,0,im.width,im.height],'scale':600/im.height,'resampling':'LANCZOS','purpose':'600 px height use view'})
 tree=ET.parse(d/'drawing.svg'); rootxml=tree.getroot(); elems=list(rootxml.iter());
 c['svg']={'attributes':rootxml.attrib,'tag_counts':{tag:sum(e.tag.split('}')[-1]==tag for e in elems) for tag in ['path','polyline','line','circle','rect']},'sha256':hashlib.sha256((d/'drawing.svg').read_bytes()).hexdigest()}
 stats['cases'][case]=c
for case,regs in regions.items():
 for region,box in regs.items():
  for name in ['original','mask','render']:
   im=Image.open(root/'cases'/case/(name+'.png'));x,y,w,h=box
   crop=im.crop((x,y,x+w,y+h)).resize((w*3,h*3),Image.Resampling.NEAREST)
   dst=out/f'{case}-{region}-{name}-3x.png';crop.save(dst)
   stats['views'].append({'file':dst.name,'source':f'cases/{case}/{name}.png','box':list(box),'scale':3,'resampling':'NEAREST','purpose':region})
(out/'measurements.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in stats.items() if k!='views'},indent=2))
