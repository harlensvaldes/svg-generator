import sys,json,hashlib,collections,xml.etree.ElementTree as ET
from pathlib import Path
import PIL
from PIL import Image
root=Path.cwd(); out=root/'results'; out.mkdir(exist_ok=True)
manifest=json.loads((root/'input-manifest.json').read_text('utf-8'))
verified={p:{'expected':h,'actual':hashlib.sha256((root/p).read_bytes()).hexdigest()} for p,h in manifest.items()}
metadata={'python':sys.version,'pillow':PIL.__version__,'numpy':'unavailable: ModuleNotFoundError in initial attempt','manifest':verified,'images':{}}
for name in ['original','mask','render']:
 p=root/'cases/K1'/f'{name}.png'; im=Image.open(p); rgba=im.convert('RGBA'); rgb=im.convert('RGB')
 counts=collections.Counter(rgb.getdata()); alpha=rgba.getchannel('A')
 fg=Image.new('1',im.size)
 fg.putdata([r>150 and g<200 and b>150 if name=='original' else max(r,g,b)<200 for r,g,b in rgb.getdata()])
 bb=fg.getbbox(); w,h=im.size
 metadata['images'][name]={'size':list(im.size),'mode':im.mode,'alpha_minmax':list(alpha.getextrema()),'unique_rgb':len(counts),'top_colors':[{'rgb':list(v),'count':c} for v,c in counts.most_common(12)],'ink_bbox_xywh':[bb[0],bb[1],bb[2]-bb[0],bb[3]-bb[1]],'ink_pixels':sum(fg.getdata()),'bottom_row_ink':sum(fg.crop((0,h-1,w,h)).getdata()),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 im.resize((round(w*600/h),600),Image.Resampling.NEAREST if name=='mask' else Image.Resampling.LANCZOS).save(out/f'{name}-600.png')
svg=ET.parse(root/'cases/K1/drawing.svg'); counter=collections.Counter(); attrs=collections.Counter()
for e in svg.iter():
 counter[e.tag.split('}')[-1]]+=1
 for k,v in e.attrib.items():
  if k in ['stroke','stroke-width','fill','style','transform']: attrs[(k,v)]+=1
metadata['svg']={'root_attributes':svg.getroot().attrib,'elements':dict(counter),'style_attributes':[{ 'attribute':k,'value':v,'count':c} for (k,v),c in attrs.items()]}
(out/'measurements.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),'utf-8')
print(json.dumps({k:v for k,v in metadata.items() if k!='manifest'},ensure_ascii=False,indent=2))
print('manifest_all_match',all(v['expected']==v['actual'] for v in verified.values()))
