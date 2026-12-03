from pathlib import Path
import json, hashlib
import numpy as np
from scipy import ndimage
from PIL import Image,ImageDraw

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
SRC=ROOT/'output/experiments/doodle-direction-20261203/v2.1/evaluation-01'
faces={'V21-01':(300,260,560,425),'V21-02':(380,90,790,270),'V21-03':(115,280,450,540),'V21-04':(375,90,740,270),'V21-05':(510,205,720,310),'V21-06':(460,150,900,455)}
# Image coordinates chosen by visual inspection; feature meaning is not inferred by component size.
points={'V21-01':[(408,375,'pupil_image_left_contact'),(499,354,'pupil_image_right_contact')],
 'V21-02':[(498,188,'dot_eye_left'),(572,162,'dot_eye_right'),(643,211,'nostril_left'),(746,167,'nostril_right')],
 'V21-03':[],
 'V21-04':[(475,193,'dot_eye_left'),(556,166,'dot_eye_right'),(606,211,'nostril_left'),(685,187,'nostril_right')],
 'V21-05':[(567,249,'pupil_left'),(668,249,'pupil_right'),(606,286,'nostril_left'),(629,286,'nostril_right')],
 'V21-06':[(562,271,'dot_eye_left'),(695,212,'dot_eye_right'),(670,382,'nostril_left'),(849,311,'nostril_right')]}
records=[]; crops=[]
def component(mask,xy):
 labels,_=ndimage.label(mask,structure=np.ones((3,3),dtype=int))
 x,y=xy; lab=int(labels[y,x])
 if not lab:return None,None
 ys,xs=np.where(labels==lab)
 return {'component_label':lab,'area':len(xs),'bbox':[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],'centroid':[float(xs.mean()),float(ys.mean())]},labels==lab
for cid,box in faces.items():
 d=OUT/cid
 ims=[Image.open(SRC/(cid+'.png')).convert('RGB'),Image.open(d/'engine-mask.png').convert('RGB'),Image.open(d/'svg-render.png').convert('RGB')]
 w,h=box[2]-box[0],box[3]-box[1]
 sheet=Image.new('RGB',(3*w*2,h*2+32),'white');draw=ImageDraw.Draw(sheet)
 for j,(im,label) in enumerate(zip(ims,['ORIGINAL','ENGINE MASK','SVG RENDER'])):
  draw.text((j*w*2+6,8),label,fill='black')
  sheet.paste(im.crop(box).resize((w*2,h*2),Image.Resampling.NEAREST),(j*w*2,32))
 sheet.save(d/'face-comparison-2x.png')
 crops.append({'id':cid,'xyxy':box,'scale':2,'resampling':'NEAREST','original_sha256':hashlib.sha256((SRC/(cid+'.png')).read_bytes()).hexdigest(),'comparison':'original / true engine mask / unchanged SVG rendered via MuPDF'})
 mask=np.load(d/'engine-mask.npy')
 render=np.asarray(ims[2].convert('L'))<128
 for x,y,name in points[cid]:
  a,ma=component(mask,(x,y));b,mb=component(render,(x,y))
  rec={'case':cid,'feature':name,'seed':[x,y],'mask':a,'render':b,'render_binary_rule':'luminance<128; descriptive measurement only','original_contact':'contact' in name}
  if a and b:
   rec.update(area_ratio=b['area']/a['area'],centroid_shift_px=float(np.linalg.norm(np.array(a['centroid'])-np.array(b['centroid']))),component_iou=float((ma&mb).sum()/(ma|mb).sum()))
  records.append(rec)
 # Native overview preserving every source pixel in separate files; thumbnail sheet is diagnostic only.
 overview=Image.new('RGB',(1254,450),'white');draw=ImageDraw.Draw(overview)
 for j,(im,label) in enumerate(zip(ims,['ORIGINAL','ENGINE MASK','SVG RENDER'])):
  draw.text((j*418+8,7),label,fill='black');overview.paste(im.resize((418,418),Image.Resampling.LANCZOS),(j*418,30))
 overview.save(d/'overview.png')
(OUT/'primitive-measurements.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
(OUT/'comparison-crops.json').write_text(json.dumps(crops,indent=2),encoding='utf-8')
print(json.dumps([{'case':r['case'],'feature':r['feature'],'area_ratio':r.get('area_ratio'),'shift_px':r.get('centroid_shift_px'),'mask_bbox':r['mask']['bbox'] if r['mask'] else None,'render_bbox':r['render']['bbox'] if r['render'] else None} for r in records],indent=2))
