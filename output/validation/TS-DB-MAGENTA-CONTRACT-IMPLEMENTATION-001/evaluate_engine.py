"""Observe existing engine only. Optional evidence outside the portable candidate."""
from pathlib import Path
import json,sys,hashlib,io,time
from dataclasses import asdict
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;R=O.parents[2];C=O/'trazostudio-magenta-c1-experimental'
sys.path.insert(0,str(R))
from svg_generator import TraceOptions,convert_image
from svg_generator.flat_color_regions import build_regions,RegionOptions
from svg_generator.image import prepare_image
def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=True)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def maskpng(p,m):Image.fromarray(np.where(m,0,255).astype('uint8')).save(p)
def white_components(m):
 labels,n=ndi.label(~m);edge=np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]])
 return int(len(set(range(1,n+1))-set(edge)))
def regions(raw,f,prefix):
 r=build_regions(raw,RegionOptions());h,w=r.labels.shape
 assert not (r.editable&r.protected).any()
 a=prepare_image(raw,TraceOptions(ink_mode='magenta')).mask;assert not (a&~r.protected).any()
 for k in ['labels','topology_labels','protected','editable']:np.save(f/(prefix+'-'+k+'.npy'),getattr(r,k))
 maskpng(f/(prefix+'-protected.png'),r.protected);maskpng(f/(prefix+'-editable.png'),r.editable)
 out=np.full((h,w,3),255,dtype='uint8');out[r.protected]=[255,0,255]
 for i,v in enumerate(r.regions,1):out[r.labels==i]=[(47*i)%200+30,(89*i)%200+30,(131*i)%200+30]
 Image.fromarray(out).save(f/(prefix+'-regions.png'))
 data={'regions':[asdict(v) for v in r.regions],'count':len(r.regions),'editable_pixels':int(r.editable.sum()),'protected_pixels':int(r.protected.sum()),'all_source_ink_protected':True,'editable_protected_overlap':0,'segmentation_hash':r.segmentation_hash}
 dump(f/(prefix+'-regions.json'),data);return r,data
def extract():
 cfg=json.loads((R/'output/validation/TS-DB-EXTRACTION-001/configuration.json').read_text());opts=TraceOptions(**cfg['options'])
 dump(O/'engine-configuration.json',{'options':asdict(opts),'baseline_profile':'SKETCH-EXTRACTION-BASELINE-001','baseline_source_comparison':{p:{'baseline':h,'current':sha(R/p),'equal':sha(R/p)==h} for p,h in cfg['pipeline_sources'].items()},'current_engine_sources':{p.name:sha(p) for p in (R/'svg_generator').glob('*.py')},'segmentation':'build_regions / RegionOptions() existing local implementation, no barriers','master_png_provenance':'P11/P12 exact top/bottom crops at scale 1 of P13 PNG; composition subtrees verified identical to master SVG, no resizing'})
 original=Image.open(C/'assets/positive/positive-basic-experimental-v2.png').convert('RGB');jobs=[]
 for name,rel,crop in [('P11','basic-strokes-marks-v2.svg',(0,0,1024,512)),('P12','basic-regions-v2.svg',(0,512,1024,1024)),('P13','positive-basic-experimental-v2.svg',None)]:
  f=O/'processing'/name;f.mkdir(parents=True,exist_ok=True)
  (f/'original.svg').write_bytes((C/'assets/positive'/rel).read_bytes());(original.crop(crop) if crop else original).save(f/'original.png')
  raw=(f/'original.png').read_bytes();svgs=[];masks=[];reports=[]
  for run in [1,2]:
   diagnostics=[];start=time.perf_counter();r=convert_image(raw,opts,_diagnostic=lambda m:diagnostics.append(m.copy()));assert len(diagnostics)==1
   m=diagnostics[0];svgs.append(r.svg);masks.append(m);dump(f/f'engine-report-{run}.json',r.report);reports.append({'run':run,'seconds':time.perf_counter()-start,'paths':len(r.strokes)})
   if run==1:
    (f/'strokes.svg').write_text(r.svg,encoding='utf-8');(f/'strokes-magenta-diagnostic.svg').write_text(r.svg.replace('#000000','#FF00FF'),encoding='utf-8')
    np.save(f/'ink-mask.npy',m);maskpng(f/'ink-mask.png',m)
    dump(f/'strokes.json',[{'points':s.points,'width':s.width,'length':s.length} for s in r.strokes])
    _,data=regions(raw,f,'original')
  assert svgs[0]==svgs[1] and np.array_equal(*masks)
  dump(f/'extraction.json',{'repeat_svg':True,'repeat_mask':True,'runs':reports,'mask_pixels':int(masks[0].sum()),'regions_original':data['count']})
  for src,target in [('strokes.svg','strokes-preview.png'),('strokes-magenta-diagnostic.svg','strokes-magenta-diagnostic.png')]:jobs.append({'source':f'processing/{name}/{src}','target':f'processing/{name}/{target}','width':original.width,'height':512 if crop else 1024})
 dump(O/'engine-render-jobs.json',jobs);print('Existing engine extraction and segmentation: 3 inputs, 6 extractions, repeat exact')
def analyze():
 rows=[]
 for name in ['P11','P12','P13']:
  f=O/'processing'/name;a=np.load(f/'ink-mask.npy');raw=(f/'strokes-magenta-diagnostic.png').read_bytes();b=prepare_image(raw,TraceOptions(ink_mode='magenta')).mask
  r,after=regions(raw,f,'extracted');before=json.loads((f/'original-regions.json').read_text());base=json.loads((f/'extraction.json').read_text())
  assert (f/'strokes-magenta-diagnostic.svg').read_text()==(f/'strokes.svg').read_text().replace('#000000','#FF00FF')
  row={'id':name,**base,'regions_extracted':after['count'],'iou':float((a&b).sum()/(a|b).sum()),'recall':float((a&b).sum()/a.sum()),'source_protected_pixels':before['protected_pixels'],'extracted_protected_pixels':after['protected_pixels'],'source_ink_covered_by_reconstructed_protection':int((a&r.protected).sum()),'original_ink_becoming_editable_if_reconstruction_used':int((a&r.editable).sum()),'source_ink_lost':int((a&~b).sum()),'own_ink_protected_original':before['all_source_ink_protected'],'own_ink_protected_extracted':after['all_source_ink_protected']}
  row.update(raw_bounded_white_components_original=white_components(a),raw_bounded_white_components_extracted=white_components(b))
  if name in ['P11','P13']:
   row['mark_probes']=[{'center':[x,y],'source_ink':bool(a[y,x]),'extracted_ink':bool(b[y,x]),'extracted_protected':bool(r.protected[y,x]),'extracted_editable':bool(r.editable[y,x])} for x,y in [(448,136),(512,136),(584,136),(832,136),(128,376)]]
  if name in ['P12','P13']:
   yy=512 if name=='P13' else 0
   row['region_probes']=[{'point':[x,y+yy],'region_id':int(r.labels[y+yy,x]),'editable':bool(r.editable[y+yy,x])} for x,y in [(192,136),(512,136),(780,72),(884,72),(832,128),(832,200),(192,376),(480,376),(758,376),(832,376)]]
   row['inside_mark']={'center':[532,376+yy],'ink':bool(b[376+yy,532]),'protected':bool(r.protected[376+yy,532]),'editable':bool(r.editable[376+yy,532])}
  rows.append(row)
  h,w=a.shape;board=Image.new('RGB',(w*5,h+30),'white');draw=ImageDraw.Draw(board)
  for i,(p,title) in enumerate([('original.png','Original'),('ink-mask.png','Real ink mask'),('strokes-preview.png','Extracted SVG black'),('original-regions.png','Original regions'),('extracted-regions.png','Extracted diagnostic regions')]):
   board.paste(Image.open(f/p).convert('RGB'),(i*w,30));draw.text((i*w+8,8),title,fill='black')
  board.save(f/'comparison.png')
 dump(O/'engine-results.json',rows);print(json.dumps(rows))
if __name__=='__main__':{'extract':extract,'analyze':analyze}[sys.argv[1]]()
