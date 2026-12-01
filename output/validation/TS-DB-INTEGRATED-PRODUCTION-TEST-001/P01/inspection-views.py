from pathlib import Path
from PIL import Image
import json,hashlib
base=Path('output/validation/TS-DB-INTEGRATED-PRODUCTION-TEST-001/P01')
for i in ['01','02']:
 d=base/f'candidate-{i}-diagnostic'; sources=[base/f'candidate-{i}-original.png',d/'mask-real.png',d/'svg-render-playwright-exact.png'];ims=[Image.open(s).convert('RGB') for s in sources]
 meta=[];sheet=Image.new('RGB',(1881,627),'white')
 for n,im in enumerate(ims):sheet.paste(im.resize((627,627),Image.Resampling.NEAREST),(n*627,0))
 sheet.save(d/'global-comparison.png')
 for name,box in [('face',(390,290,850,560)),('tail-glove',(80,735,460,1070)),('raised-glove',(810,500,1050,810))]:
  x0,y0,x1,y1=box;w=(x1-x0)*2;h=(y1-y0)*2;sheet=Image.new('RGB',(w*3,h),'white')
  for n,im in enumerate(ims):sheet.paste(im.crop(box).resize((w,h),Image.Resampling.NEAREST),(n*w,0))
  fn=name+'-comparison-2x.png';sheet.save(d/fn);meta.append({'file':fn,'source_order':['original','mask_real','svg_render'],'box_xywh':[x0,y0,x1-x0,y1-y0],'scale':2,'resampling':'NEAREST','source_hashes':{str(s):hashlib.sha256(s.read_bytes()).hexdigest() for s in sources}})
 (d/'inspection-views.json').write_text(json.dumps({'global_scale':0.5,'global_resampling':'NEAREST','crops':meta},indent=2),encoding='utf-8')
 print(i,[im.size for im in ims])
