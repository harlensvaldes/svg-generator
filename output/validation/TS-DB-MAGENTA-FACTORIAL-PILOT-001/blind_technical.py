from prepare import *
from PIL import Image,ImageDraw
key=json.loads((O/'blinding-key-private.json').read_text());base={x['id']:x for x in json.loads((O/'blind/manifest.json').read_text())};out=[]
for k in key:
 b=k['blind_id'];id=k['request_id'];f=O/'processing'/id
 d=json.loads((f/'metrics.json').read_text());entry={'id':b,'subject':base[b]['subject'],'variant':base[b]['variant'],'original':base[b]['image'],'dimensions':d['dimensions'],'mask_pixels':d['mask_pixels'],'svg_paths':d['svg_paths'],'region_count_before':d['original_segmentation']['count'],'region_count_after':d.get('extracted_segmentation',{}).get('count'),'own_ink_protected':d['original_segmentation'].get('all_own_ink_protected'),'reconstruction_iou':d.get('reconstruction_iou'),'files':{}}
 for src,label in [('ink-mask.png','mask'),('strokes-preview.png','svg'),('original-regions.png','regions-original'),('extracted-regions.png','regions-extracted'),('comparison.png','comparison')]:
  if (f/src).exists():dest=O/'blind'/f'{b}-{label}.png';dest.write_bytes((f/src).read_bytes());entry['files'][label]=dest.name
 # Broad upper-half crop at native scale keeps faces of all three subjects visible.
 w,h=d['dimensions'];bottom=int(h*.52);board=Image.new('RGB',(w*3,bottom+24),'white');draw=ImageDraw.Draw(board)
 for i,(p,title) in enumerate([(O/'blind'/base[b]['image'],'Original'),(f/'ink-mask.png','Real ink mask'),(f/'strokes-preview.png','SVG preview')]):
  board.paste(Image.open(p).convert('RGB').crop((0,0,w,bottom)),(i*w,24));draw.text((i*w+8,4),title,fill='black')
 dest=O/'blind'/f'{b}-face-comparison.png';board.save(dest);entry['files']['face-comparison']=dest.name;out.append(entry)
dump(O/'blind/technical-manifest.json',out);print('Blind technical cases',len(out))
