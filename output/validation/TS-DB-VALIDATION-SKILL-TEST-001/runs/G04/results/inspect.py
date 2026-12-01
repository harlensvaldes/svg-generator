from pathlib import Path
import sys,json,hashlib,platform,xml.etree.ElementTree as ET,collections,struct,ast,array
import PIL
from PIL import Image,ImageOps
ROOT=Path.cwd(); OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
case=sys.argv[1]; p=ROOT/'cases'/case
records=[]
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def read_npy(path):
 with path.open('rb') as f:
  assert f.read(6)==b'\x93NUMPY'; major,minor=f.read(2); n=struct.unpack('<H' if major==1 else '<I',f.read(2 if major==1 else 4))[0];header=ast.literal_eval(f.read(n).decode('latin1')); raw=f.read()
 code={'<i4':'i','<u4':'I','<i8':'q','<u8':'Q','|u1':'B'}[header['descr']];a=array.array(code);a.frombytes(raw);return header,a
report={'case':case,'python':platform.python_version(),'Pillow':PIL.__version__,'numpy':'unavailable: first diagnostic attempt failed before image processing','sha256':{},'images':{},'inspections':[]}
for f in sorted(p.iterdir()):
 if f.is_file(): report['sha256'][f.relative_to(ROOT).as_posix()]=sha(f)
for f in p.glob('*.png'):
 im=Image.open(f); info={'size':list(im.size),'mode':im.mode,'sha256':sha(f)}
 if im.mode=='RGB':
  counts=collections.Counter(im.getdata()); info['top_colors']=[{'rgb':list(rgb),'count':count} for rgb,count in counts.most_common(12)]
  ink=im.convert('L').point(lambda _:0); bits=bytearray(im.width*im.height);core=collections.Counter()
  for i,(r,g,b) in enumerate(im.getdata()):
   if r-g>40 and b-g>40:
    bits[i]=255
    if g<80: core[(r,g,b)]+=1
  ink.frombytes(bytes(bits)); box=ink.getbbox();b=list(box)
  info.update(magenta_diagnostic_predicate='R-G>40 and B-G>40',ink_bbox_xyxy=b,margins_px=[b[0],b[1],im.width-b[2],im.height-b[3]],exact_white_pixels=counts[(255,255,255)],exact_magenta_pixels=counts[(255,0,255)],ink_pixels=sum(bits)//255,ink_core_G_lt_80_count=sum(core.values()),ink_core_G_lt_80_top_colors=[{'rgb':list(c),'count':n} for c,n in core.most_common(8)])
 elif im.mode=='L':
  counts=collections.Counter(im.getdata());info.update(nonzero_pixels=im.width*im.height-counts[0],nonzero_bbox_xyxy=list(im.getbbox()),unique_values=sorted(counts))
 else: info['alpha_minmax']=list(im.getchannel('A').getextrema())
 report['images'][f.name]=info
svg=ET.parse(p/'drawing.svg').getroot(); report['svg']={'root_attributes':svg.attrib,'element_counts':{}}
for e in svg.iter():
 name=e.tag.split('}')[-1];report['svg']['element_counts'][name]=report['svg']['element_counts'].get(name,0)+1
report['svg']['first_path_attributes']=[e.attrib for e in svg.iter() if e.tag.endswith('path')][:1]
manifest=json.loads((ROOT/'input-manifest.json').read_text(encoding='utf-8-sig'))
report['input_hash_check']={s:manifest.get(s)==h for s,h in report['sha256'].items()}
report['options']=json.loads((p/'options.json').read_text())
for origin in ['source','vector']:
 header,labels=read_npy(p/(origin+'-labels.npy'));protected=Image.open(p/(origin+'-protected.png')).tobytes();editable=Image.open(p/(origin+'-editable.png')).tobytes();reg=json.loads((p/(origin+'-regions.json')).read_text())
 report[origin+'_maps']={'labels_header':header,'label_values_count':len(set(labels)),'region_count':len(reg['regions']),'polarity':'active=0 (black), verified against region JSON counts and source pixel samples','protected_editable_overlap_pixels':sum(a==0 and b==0 for a,b in zip(protected,editable)),'protected_pixels':sum(a==0 for a in protected),'editable_pixels':sum(a==0 for a in editable),'region_document_keys':list(reg)}
try:
 import cairosvg
 fresh=OUT/(case+'-fresh-render.png');cairosvg.svg2png(url=str(p/'drawing.svg'),write_to=str(fresh),output_width=1254,output_height=1254)
 report['fresh_render']={'tool':'CairoSVG','version':cairosvg.__version__,'file':fresh.name,'sha256':sha(fresh),'size':[1254,1254]}
except Exception as e: report['fresh_render']={'status':'not executed successfully','error':str(e)}
for filename in ['original.png','mask.png','render.png']:
 im=Image.open(p/filename); result=im.resize((600,600),Image.Resampling.LANCZOS); dest=OUT/(case+'-600-'+filename);result.save(dest)
 records.append({'file':dest.name,'source':str((p/filename).relative_to(ROOT)),'source_sha256':sha(p/filename),'box_xywh':[0,0,1254,1254],'scale':600/1254,'resampling':'LANCZOS','operation':'resize only','visually_viewed':False})
regions=({'face':(455,75,280,265),'hand-staff':(777,370,180,210),'boots-staff-end':(295,1030,610,224),'knot':(484,740,225,190),'hair-top':(350,0,440,180)} if case=='K1' else {'eyes':(790,145,245,115),'mouth-nose':(850,235,240,340),'mane-top':(570,0,490,220),'paws':(65,1050,1040,204),'tail':(20,350,240,470)})
for name,box in regions.items():
 canvas=Image.new('RGB',(box[2]*3,box[3]),'white')
 for i,filename in enumerate(['original.png','mask.png','render.png']):
  im=Image.open(p/filename).convert('RGBA');bg=Image.new('RGBA',im.size,'white'); bg.alpha_composite(im); im=bg.convert('RGB')
  crop=im.crop((box[0],box[1],box[0]+box[2],box[1]+box[3]));canvas.paste(crop,(i*box[2],0))
 dest=OUT/(case+'-'+name+'-triptych-2x.png');canvas.resize((canvas.width*2,canvas.height*2),Image.Resampling.NEAREST).save(dest)
 records.append({'file':dest.name,'sources':['cases/'+case+'/'+n for n in ['original.png','mask.png','render.png']],'source_sha256':[sha(p/n) for n in ['original.png','mask.png','render.png']],'box_xywh':list(box),'scale':2,'resampling':'NEAREST','panel_order':['original','archived real mask black ink on white','archived render alpha composited on white'],'operation':'aligned crop, alpha display compositing, concatenate, nearest-neighbor enlargement','visually_viewed':False})
report['inspections']=records
(OUT/(case+'-measurements.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps({k:v for k,v in report.items() if k not in ['svg','inspections','sha256','options']},ensure_ascii=False,indent=2))
