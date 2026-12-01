"""Fixed existing TrazoStudio pipeline for each first original. No alternative tracing."""
from prepare import *
import io,time,traceback
from dataclasses import asdict
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
sys_path=str(R)
import sys
sys.path.insert(0,sys_path)
from svg_generator import TraceOptions,convert_image
from svg_generator.image import prepare_image
from svg_generator.flat_color_regions import build_regions,RegionOptions
CFG=json.loads((R/'output/validation/TS-DB-EXTRACTION-001/configuration.json').read_text())
OPTIONS=TraceOptions(**CFG['options'])
def maskpng(p,m):Image.fromarray(np.where(m,0,255).astype('uint8')).save(p)
def regions(raw,f,prefix):
 try:
  r=build_regions(raw,RegionOptions());h,w=r.labels.shape
  for k in ['labels','topology_labels','protected','editable']:np.save(f/(prefix+'-'+k+'.npy'),getattr(r,k))
  maskpng(f/(prefix+'-protected.png'),r.protected);maskpng(f/(prefix+'-editable.png'),r.editable)
  a=prepare_image(raw,OPTIONS).mask
  data={'regions':[asdict(v) for v in r.regions],'count':len(r.regions),'editable_pixels':int(r.editable.sum()),'protected_pixels':int(r.protected.sum()),'all_own_ink_protected':not bool((a&~r.protected).any()),'protected_editable_overlap':int((r.protected&r.editable).sum()),'segmentation_hash':r.segmentation_hash}
  im=np.full((h,w,3),255,dtype='uint8');im[r.protected]=[255,0,255]
  for i,v in enumerate(r.regions,1):im[r.labels==i]=[(47*i)%200+30,(89*i)%200+30,(131*i)%200+30]
  Image.fromarray(im).save(f/(prefix+'-regions.png'))
 except Exception as ex:data={'error':type(ex).__name__+': '+str(ex),'count':None}
 dump(f/(prefix+'-regions.json'),data);return data
def extract(id):
 source=O/'calls'/id;pres=source/'preservation.json'
 if not pres.exists():return {'id':id,'status':'NO ORIGINAL'}
 metadata=json.loads(pres.read_text());p=source/metadata['original'];assert sha(p)==metadata['sha256']
 f=O/'processing'/id;f.mkdir(exist_ok=True)
 if (f/'metrics.json').exists():return json.loads((f/'metrics.json').read_text())
 raw=p.read_bytes();(f/metadata['original']).write_bytes(raw)
 im=Image.open(io.BytesIO(raw));rgba=np.array(im.convert('RGBA'));rgb=rgba[:,:,:3];colors,counts=np.unique(rgb.reshape(-1,3),axis=0,return_counts=True)
 data={'id':id,'original_sha256':sha(p),'dimensions':list(im.size),'mode':im.mode,'opaque':bool((rgba[:,:,3]==255).all()),'exact_magenta':int(np.all(rgb==[255,0,255],axis=2).sum()),'exact_white':int(np.all(rgb==255,axis=2).sum()),'unique_RGB':len(colors),'top_RGB':[[*map(int,colors[i]),int(counts[i])] for i in np.argsort(-counts)[:10]]}
 diag=[];start=time.perf_counter()
 try:
  result=convert_image(raw,OPTIONS,_diagnostic=lambda m:diag.append(m.copy()))
  (f/'strokes.svg').write_text(result.svg,encoding='utf-8');(f/'strokes-magenta-diagnostic.svg').write_text(result.svg.replace('#000000','#FF00FF'),encoding='utf-8')
  dump(f/'engine-report.json',result.report)
  dump(f/'strokes.json',[{'points':s.points,'width':s.width,'length':s.length} for s in result.strokes])
  data.update(status='EXTRACTED',svg_paths=len(result.strokes),seconds=time.perf_counter()-start)
 except Exception as ex:data.update(status='EXTRACTION ERROR',error=type(ex).__name__+': '+str(ex),seconds=time.perf_counter()-start)
 if diag:
  m=diag[0];np.save(f/'ink-mask.npy',m);maskpng(f/'ink-mask.png',m)
  yy,xx=np.nonzero(m);data['mask_pixels']=int(m.sum());data['components8']=int(ndi.label(m,np.ones((3,3)))[1])
  if len(xx):data['ink_bbox']=[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)];data['margins_TBLR_px']=[int(yy.min()),int(im.height-1-yy.max()),int(xx.min()),int(im.width-1-xx.max())]
 data['original_segmentation']=regions(raw,f,'original')
 dump(f/'metrics.json',data);return data
def prepare_jobs():
 jobs=[]
 for row in json.loads((O/'frozen/matrix.json').read_text()):
  f=O/'processing'/row['id'];p=f/'metrics.json'
  if not p.exists():continue
  d=json.loads(p.read_text())
  if d['status']!='EXTRACTED':continue
  w,h=d['dimensions']
  for src,target in [('strokes.svg','strokes-preview.png'),('strokes-magenta-diagnostic.svg','strokes-magenta-diagnostic.png')]:jobs.append({'source':f'processing/{row["id"]}/{src}','target':f'processing/{row["id"]}/{target}','width':w,'height':h})
 dump(O/'render-jobs.json',jobs);print('Preview jobs',len(jobs))
def finish():
 allrows=[]
 for row in json.loads((O/'frozen/matrix.json').read_text()):
  f=O/'processing'/row['id'];p=f/'metrics.json'
  if not p.exists():allrows.append({'id':row['id'],'status':'NO AVAILABLE IMAGE'});continue
  d=json.loads(p.read_text())
  if (f/'strokes-magenta-diagnostic.png').exists():
   raw=(f/'strokes-magenta-diagnostic.png').read_bytes();d['extracted_segmentation']=regions(raw,f,'extracted')
   a=np.load(f/'ink-mask.npy');b=prepare_image(raw,OPTIONS).mask
   d['reconstruction_iou']=float((a&b).sum()/max(1,(a|b).sum()));d['reconstruction_recall']=float((a&b).sum()/max(1,a.sum()));d['original_ink_lost']=int((a&~b).sum())
   if (f/'extracted-editable.npy').exists():d['original_ink_editable_if_reconstruction_used']=int((a&np.load(f/'extracted-editable.npy')).sum())
   assert (f/'strokes-magenta-diagnostic.svg').read_text()==(f/'strokes.svg').read_text().replace('#000000','#FF00FF')
  # Compact comparative board; the original and full-size diagnostic files remain intact.
  w,h=d['dimensions'];bw=384;bh=max(1,round(h*bw/w));board=Image.new('RGB',(bw*5,bh+24),'white');draw=ImageDraw.Draw(board)
  source=next((f/p.name for p in (O/'calls'/row['id']).glob('original.*')),None)
  panels=[(source,'Original'),(f/'ink-mask.png','Real ink mask'),(f/'strokes-preview.png','SVG preview'),(f/'original-regions.png','Original regions'),(f/'extracted-regions.png','Diagnostic regions')]
  for i,(p,title) in enumerate(panels):
   draw.text((i*bw+4,4),title,fill='black')
   if p and p.exists():board.paste(Image.open(p).convert('RGB').resize((bw,bh),Image.Resampling.LANCZOS),(i*bw,24))
  board.save(f/'comparison.png');dump(f/'metrics.json',d);allrows.append(d)
 dump(O/'technical-results.json',allrows);print('Technical results',len(allrows))
if __name__=='__main__':
 dump(O/'engine-configuration.json',{'options':asdict(OPTIONS),'pipeline_sources':{p:{'baseline':h,'current':sha(R/p),'equal':sha(R/p)==h} for p,h in CFG['pipeline_sources'].items()},'segmentation_source_sha256':sha(R/'svg_generator/flat_color_regions.py'),'segmentation':'build_regions / RegionOptions() existing, no barriers; no parameter tuning'})
 if sys.argv[1]=='extract':
  ids=sys.argv[2:] or [r['id'] for r in json.loads((O/'frozen/matrix.json').read_text())]
  for id in ids:
   d=extract(id);print(json.dumps({k:d[k] for k in ['id','status','svg_paths','mask_pixels','error'] if k in d}))
  prepare_jobs()
 elif sys.argv[1]=='finish':finish()
