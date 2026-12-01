from pathlib import Path
import hashlib,json,sys,xml.etree.ElementTree as ET
from PIL import Image,ImageChops,__version__ as pillow_version
root=Path.cwd(); out=root/'results'; out.mkdir(exist_ok=True)
manifest=json.loads((root/'input-manifest.json').read_text('utf-8-sig'))
checks={p:{'expected':h,'actual':hashlib.sha256((root/p).read_bytes()).hexdigest()} for p,h in manifest.items()}
for c in checks.values():c['match']=c['expected']==c['actual']
metrics={'python':sys.version,'pillow':pillow_version,'hash_checks':checks,'cases':{}}
log=[]
for case in ['K1','K2']:
 d=root/'cases'/case; m={}
 for name in ['original','mask','render']:
  path=d/(name+'.png'); im=Image.open(path); rgb=im.convert('RGB')
  colors=rgb.getcolors(rgb.width*rgb.height)
  diff=ImageChops.difference(rgb,Image.new('RGB',rgb.size,'white'))
  bb=diff.getbbox()
  m[name]={'size':list(im.size),'mode':im.mode,'extrema':im.getextrema(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'nonwhite_bbox':bb,'color_count':len(colors),'top_colors':sorted(colors,reverse=True)[:12]}
  if name=='original':
   pix=rgb.getdata(); total=rgb.width*rgb.height
   exactw=sum(v==(255,255,255) for v in pix); exactm=sum(v==(255,0,255) for v in pix)
   puremagenta_family=sum(r==255 and b==255 for r,g,b in pix)
   m[name].update({'exact_white':exactw,'exact_magenta':exactm,'magenta_white_axis':puremagenta_family,'off_magenta_white_axis':total-puremagenta_family,'alpha_extrema':im.getchannel('A').getextrema() if 'A' in im.getbands() else None})
  use=rgb.resize((round(rgb.width*600/rgb.height),600),Image.Resampling.LANCZOS)
  dest=out/(case+'_'+name+'_use600.png');use.save(dest)
  log.append({'id':case+'_'+name+'_use600','source':'cases/'+case+'/'+name+'.png','source_sha256':m[name]['sha256'],'box_xywh':[0,0,rgb.width,rgb.height],'output':dest.name,'output_size':list(use.size),'scale':600/rgb.height,'resampling':'Pillow LANCZOS','seen':False})
 svg=ET.parse(d/'drawing.svg').getroot();m['svg']={'root_attributes':svg.attrib,'elements':len(list(svg.iter())),'path_count':sum(e.tag.endswith('path') for e in svg.iter()),'sha256':checks['cases/'+case+'/drawing.svg']['actual']}
 metrics['cases'][case]=m
(out/'metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),'utf-8')
(out/'inspection-log.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),'utf-8')
print(json.dumps({'hashes_match':all(v['match'] for v in checks.values()),'python':sys.version,'pillow':pillow_version,'cases':metrics['cases']},ensure_ascii=False,indent=2))
