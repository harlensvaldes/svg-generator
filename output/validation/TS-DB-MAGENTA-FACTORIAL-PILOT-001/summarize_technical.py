from prepare import *
import numpy as np
from PIL import Image,ImageDraw
data=json.loads((O/'technical-results.json').read_text(encoding='utf-8'));rows=[]
for d in data:
 if d['status']!='EXTRACTED':continue
 id=d['id'];f=O/'processing'/id;pres=json.loads((O/'calls'/id/'preservation.json').read_text())
 rgb=np.array(Image.open(O/'calls'/id/pres['original']).convert('RGB'));m=np.load(f/'ink-mask.npy');colors,counts=np.unique(rgb[m],axis=0,return_counts=True)
 hist=[{'rgb':list(map(int,colors[i])),'pixels':int(counts[i])} for i in np.argsort(-counts)[:10]]
 before=d['original_segmentation'];after=d['extracted_segmentation']
 rows.append({'id':id,'dimensions':d['dimensions'],'exact_magenta':d['exact_magenta'],'exact_white':d['exact_white'],'unique_RGB':d['unique_RGB'],'mask_pixels':d['mask_pixels'],'components8':d['components8'],'svg_paths':d['svg_paths'],'margins_TBLR_px':d['margins_TBLR_px'],'regions_original':before['count'],'usable_regions_original':sum(x['editable_area']>0 for x in before['regions']),'tiny_regions_original':sum(x['tiny'] for x in before['regions']),'regions_extracted':after['count'],'usable_regions_extracted':sum(x['editable_area']>0 for x in after['regions']),'own_ink_protected_original':before['all_own_ink_protected'],'own_ink_protected_extracted':after['all_own_ink_protected'],'editable_protected_overlap_original':before['protected_editable_overlap'],'editable_protected_overlap_extracted':after['protected_editable_overlap'],'iou':d['reconstruction_iou'],'recall':d['reconstruction_recall'],'original_ink_lost':d['original_ink_lost'],'original_ink_editable_if_reconstruction_used':d['original_ink_editable_if_reconstruction_used'],'top_ink_rgb':hist})
dump(O/'technical-summary.json',rows)
fields=['id','mask_pixels','components8','svg_paths','exact_magenta','exact_white','unique_RGB','regions_original','usable_regions_original','tiny_regions_original','regions_extracted','usable_regions_extracted','iou','recall','original_ink_lost','original_ink_editable_if_reconstruction_used']
with (O/'technical-metrics.csv').open('w',encoding='utf-8',newline='') as stream:
 w=csv.DictWriter(stream,fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
# Comparative boards preserve source originals separately, never used as generator inputs.
matrix=json.loads((O/'frozen/matrix.json').read_text());conditions=['C0-R0','C0-R1','C1-R0','C1-R1']
for subject in ['DRUID','DALMATIAN','LION']:
 for variant in ['basic','advanced']:
  board=Image.new('RGB',(1536,430),'white');draw=ImageDraw.Draw(board)
  for i,condition in enumerate(conditions):
   row=next(x for x in matrix if x['subject']==subject and x['variant']==variant and x['condition']==condition);f=O/'calls'/row['id'];p=f/'preservation.json'
   draw.text((i*384+8,5),condition+' '+row['id'],fill='black')
   if p.exists():
    raw=f/json.loads(p.read_text())['original'];im=Image.open(raw).convert('RGB');im.thumbnail((384,384),Image.Resampling.LANCZOS);board.paste(im,(i*384,30))
   else:draw.text((i*384+8,180),'BLOCKED - no replacement',fill='black')
  board.save(O/f'comparison-{subject}-{variant}.png')
print(json.dumps({'images':len(rows),'all_own_ink_protected':all(r['own_ink_protected_original'] and r['own_ink_protected_extracted'] for r in rows),'overlap':sum(r['editable_protected_overlap_original']+r['editable_protected_overlap_extracted'] for r in rows),'exact_magenta_zero_images':sum(r['exact_magenta']==0 for r in rows),'ink_mode_colors':[r['top_ink_rgb'][0] for r in rows[:3]]}))
