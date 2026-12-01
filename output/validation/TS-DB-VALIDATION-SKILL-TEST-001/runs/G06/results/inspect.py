from pathlib import Path
from PIL import Image, ImageChops
from collections import Counter
import hashlib,json,xml.etree.ElementTree as ET, platform
root=Path.cwd(); out=root/'results';out.mkdir(exist_ok=True)
manifest=json.loads((root/'input-manifest.json').read_text(encoding='utf-8'))
hashes={k:hashlib.sha256((root/k).read_bytes()).hexdigest() for k in manifest}
verification={k:{'expected':manifest[k],'actual':v,'matches':v==manifest[k]} for k,v in hashes.items()}
(out/'manifest-verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8')
metrics={}
for rel in ['cases/K1/original.png','cases/K1/mask.png','cases/K1/render.png','cases/K2/original.png']:
 im=Image.open(root/rel); rgb=im.convert('RGB'); counts=Counter(rgb.getdata()); w,h=im.size
 ink=rgb.point(lambda _:0)
 coords=[]
 ink_mask=Image.new('L',(w,h)); ink_mask.putdata([255 if r>200 and b>200 and g<100 else 0 for r,g,b in rgb.getdata()])
 # For black artefacts identify dark pixels instead.
 if 'original' not in rel:
  ink_mask.putdata([255 if max(r,g,b)<128 else 0 for r,g,b in rgb.getdata()])
 bbox=ink_mask.getbbox(); margins=[bbox[0],bbox[1],w-bbox[2],h-bbox[3]] if bbox else None
 metrics[rel]={'mode':im.mode,'dimensions':[w,h],'sha256':hashlib.sha256((root/rel).read_bytes()).hexdigest(),'top_colors':counts.most_common(12),'unique_colors':len(counts),'exact_magenta':counts[(255,0,255)],'exact_white':counts[(255,255,255)],'non_exact_white_or_magenta':w*h-counts[(255,0,255)]-counts[(255,255,255)],'ink_bbox_exclusive_xyxy':bbox,'margins_ltrb_px':margins,'margin_percent_ltrb':[round(v/(w if i in [0,2] else h)*100,4) for i,v in enumerate(margins)] if margins else None}
 rsz=rgb.resize((600,600),Image.Resampling.LANCZOS);rsz.save(out/(rel.split('/')[1]+'_'+Path(rel).stem+'_600.png'))
svg=ET.parse(root/'cases/K1/drawing.svg').getroot()
metrics['svg']={'root_attributes':svg.attrib,'elements':dict(Counter(e.tag.split('}')[-1] for e in svg.iter())),'path_attributes_sample':[e.attrib for e in svg.iter() if e.tag.endswith('path')][:1]}
# Do not dump large path data.
metrics['svg']['path_attributes_sample']=[{k:v for k,v in a.items() if k!='d'} for a in metrics['svg']['path_attributes_sample']]
metrics['tools']={'python':platform.python_version(),'pillow':Image.__version__,'numpy':False,'cairosvg':False,'motor':'not supplied','new_extraction':False,'new_svg_render':False}
(out/'metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
print(json.dumps(metrics,indent=2))
