import sys,json,hashlib,xml.etree.ElementTree as ET,collections,struct,ast
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops
import PIL
base=Path.cwd(); out=base/'results'; records=[]; data={'python':sys.version,'Pillow':PIL.__version__,'numpy':'unavailable: first attempt ModuleNotFoundError; fallback Pillow and stdlib','hashes':{},'cases':{}}
manifest=json.loads((base/'input-manifest.json').read_text('utf-8'))
for name,expected in manifest.items():
 actual=hashlib.sha256((base/name).read_bytes()).hexdigest(); data['hashes'][name]={'sha256':actual,'matches_manifest':actual==expected}
for case in ['K1','K2']:
 p=base/'cases'/case; c={}; data['cases'][case]=c
 for name in ['original.png','mask.png','render.png','source-protected.png','source-editable.png','vector-protected.png','vector-editable.png']:
  im=Image.open(p/name); c[name]={'mode':im.mode,'size':im.size,'extrema':im.getextrema()}
  if name=='original.png':
   rgb=im.convert('RGB'); counts=collections.Counter(rgb.getdata()); ink=Image.new('1',im.size);ink.putdata([r>150 and g<150 and b>150 for r,g,b in rgb.getdata()]);bbox=ink.getbbox();c['ink_bbox_xyxy']=bbox;c['margins_ltrb']=[bbox[0],bbox[1],im.width-bbox[2],im.height-bbox[3]];c['top_colors']=[{'rgb':col,'pixels':n} for col,n in counts.most_common(10)];c['unique_rgb_count']=len(counts); c['exact_white_pixels']=counts[(255,255,255)];c['exact_magenta_pixels']=counts[(255,0,255)]
 for pref in ['source','vector']:
  with open(p/f'{pref}-labels.npy','rb') as f:
   magic=f.read(8);n=struct.unpack('<H',f.read(2))[0];header=ast.literal_eval(f.read(n).decode('latin1'))
  c[pref+'_label_header']=header; regions=json.loads((p/f'{pref}-regions.json').read_text('utf-8')); c[pref+'_regions_summary']={k:v for k,v in regions.items() if k!='regions'}
  prot=Image.open(p/f'{pref}-protected.png').convert('1');edit=Image.open(p/f'{pref}-editable.png').convert('1');c[pref+'_actual_overlap']=sum(bool(v) for v in ImageChops.logical_and(prot,edit).getdata())
 tree=ET.parse(p/'drawing.svg'); root=tree.getroot(); paths=root.findall('.//{http://www.w3.org/2000/svg}path'); c['svg']={'root_attributes':root.attrib,'path_count':len(paths),'example_path_attributes':[{k:v for k,v in el.attrib.items() if k!='d'} for el in paths[:3]]}
 panels=[]
 for name in ['original.png','mask.png','render.png']:
  im=Image.open(p/name).convert('RGB');target=(round(im.width*600/im.height),600);native=im.size;im=im.resize(target,Image.Resampling.LANCZOS);panels.append((name,im));records.append({'output':f'{case}-global-600.png','source':f'cases/{case}/{name}','source_sha256':data['hashes'][f'cases/{case}/{name}']['sha256'],'box_xywh':[0,0,*native],'scale':600/native[1],'resampling':'Pillow LANCZOS','panel_offset':[sum(x[1].width for x in panels[:-1]),30]})
 sheet=Image.new('RGB',(sum(i.width for _,i in panels),630),'#dddddd');draw=ImageDraw.Draw(sheet);xx=0
 for name,im in panels:draw.text((xx+5,5),name,fill='black');sheet.paste(im,(xx,30));xx+=im.width
 sheet.save(out/f'{case}-global-600.png')
(out/'technical-checks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf-8');(out/'inspection-log.json').write_text(json.dumps(records,indent=2),'utf-8')
print(json.dumps({'python':data['python'],'Pillow':data['Pillow'],'all_manifest_match':all(x['matches_manifest'] for x in data['hashes'].values()),'cases':data['cases']},ensure_ascii=False,indent=2))
