"""Measurements of archived arrays/SVG data only; no tracing, segmentation or rendering."""
from prepare_review import *
import numpy as np
from PIL import Image,ImageDraw
index=load(O/'history-index.json');results=[]
for row in index:
 id=row['id'];f=P/'processing'/id
 assert sha(R/row['original'])==row['original_sha256'] and sha(R/row['svg'])==row['svg_sha256']
 a=np.load(f/'ink-mask.npy');protected=np.load(f/'original-protected.npy');editable=np.load(f/'original-editable.npy')
 ep=np.load(f/'extracted-protected.npy');ee=np.load(f/'extracted-editable.npy');labels=np.load(f/'original-labels.npy');elabels=np.load(f/'extracted-labels.npy')
 strokes=load(f/'strokes.json');report=load(f/'engine-report.json');metrics=load(f/'metrics.json')
 results.append({'id':id,'source_original_sha256':row['original_sha256'],'source_svg_sha256':row['svg_sha256'],'mask_pixels':int(a.sum()),'mask_ink_not_protected_original':int((a&~protected).sum()),'editable_protected_overlap_original':int((editable&protected).sum()),'editable_protected_overlap_extracted':int((ee&ep).sum()),'original_ink_editable_if_reconstruction_used':int((a&ee).sum()),'regions_original':metrics['original_segmentation']['count'],'editable_regions_original':sum(x['editable_area']>0 for x in metrics['original_segmentation']['regions']),'tiny_regions_original':sum(x['tiny'] for x in metrics['original_segmentation']['regions']),'regions_extracted':metrics['extracted_segmentation']['count'],'iou':metrics['reconstruction_iou'],'recall':metrics['reconstruction_recall'],'source_ink_lost':metrics['original_ink_lost'],'margins_TBLR_px':metrics['margins_TBLR_px'],'paths':len(strokes),'stroke_width_min':min(x['width'] for x in strokes),'stroke_width_max':max(x['width'] for x in strokes),'paths_shorter_than_own_width':sum(x['length']<x['width'] for x in strokes),'drawn_length_estimate':report.get('drawn_length_estimate'),'pen_up_distance':report.get('pen_up_distance'),'max_pen_up_jump':report.get('max_pen_up_jump'),'svg_bytes':(R/row['svg']).stat().st_size,'animation_scope':'Only archived geometry/ordering metrics; no player, import or animation executed','source_metrics':str((f/'metrics.json').relative_to(R))})
for subject in ['LION','DRUID','DALMATIAN']:
 subset=[x for x in index if x['subject']==subject];bw=320;bh=350;board=Image.new('RGB',(bw*2,len(subset)*bh),'white');draw=ImageDraw.Draw(board)
 for n,row in enumerate(subset):
  draw.text((6,n*bh+4),row['id']+' / '+row['variant']+'  ORIGINAL                         SVG',fill='black')
  for j,key in enumerate(['original','preview']):
   im=Image.open(R/row[key]).convert('RGB');im.thumbnail((bw,320),Image.Resampling.LANCZOS);board.paste(im,(j*bw,n*bh+26))
 board.save(O/'gallery'/('contact-'+subject.lower()+'.png'))
dump(O/'existing-technical-measurements.json',results)
print(json.dumps({'images':len(results),'historical_sources_hashes_equal':True,'unprotected_mask_ink':sum(x['mask_ink_not_protected_original'] for x in results),'protected_editable_overlap':sum(x['editable_protected_overlap_original']+x['editable_protected_overlap_extracted'] for x in results),'path_range':[min(x['paths'] for x in results),max(x['paths'] for x in results)],'only_archived_data':True}))
