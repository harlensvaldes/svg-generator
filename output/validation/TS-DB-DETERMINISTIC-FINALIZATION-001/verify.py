from pathlib import Path
import json, sys, io, hashlib, xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]; sys.path.insert(0,str(ROOT))
from svg_generator.image import magenta_ink_mask
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions
def normalize(a,m):
    s=a.astype(np.int16); strength=np.maximum(0,np.minimum(s[:,:,0]-s[:,:,1],s[:,:,2]-s[:,:,1]))
    strength=np.where(m,np.maximum(strength,20),np.where(ndi.binary_dilation(m,iterations=1),np.minimum(strength,19),0))
    strength=np.where(strength>=180,255,strength).astype(np.uint8)
    out=np.full_like(a,255); out[:,:,1]=255-strength
    return out
def png(a):
    b=io.BytesIO(); Image.fromarray(a).save(b,format='PNG',optimize=False); return b.getvalue()
sha=lambda b:hashlib.sha256(b).hexdigest()
data=json.loads((HERE/'results.json').read_text(encoding='utf-8')); report=[]
for x in data['cases']:
    src=ROOT/x['source']; raw=src.read_bytes(); a=np.asarray(Image.open(io.BytesIO(raw)).convert('RGB')); h,w=a.shape[:2]
    mask=magenta_ink_mask(a,np.full((h,w),255,np.uint8)); repeat=png(normalize(a,mask)); folder=HERE/x['id']
    q=np.asarray(Image.open(folder/'normalized.png').convert('RGB')); delta=(a.astype(np.int16)[:,:,0]-a.astype(np.int16)[:,:,1]); dark=(a.min(axis=2)<230)
    paths=[]
    for stage in ['before','after']:
        tree=ET.parse(folder/f'{stage}.svg'); paths.append([e.attrib for e in tree.getroot().iter() if e.tag.endswith('path')])
    report.append({'id':x['id'],'original_hash_matches':sha(raw)==x['source_sha256'],'independent_process_png_repeat':sha(repeat)==x['normalized_sha256'],'outside_mask_dark_pixels_changed':int((~mask & dark & np.any(a!=q,axis=2)).sum()),'outside_mask_chromatic_pixels_removed':int((~mask & (delta>=3) & np.all(q==255,axis=2)).sum()),'paths_before':len(paths[0]),'paths_after':len(paths[1]),'same_ordered_d': [p.get('d') for p in paths[0]]==[p.get('d') for p in paths[1]],'shared_d_count':len(set(p.get('d') for p in paths[0]) & set(p.get('d') for p in paths[1]))})
first=data['cases'][0]; raw=(ROOT/first['source']).read_bytes(); m=[]; res=convert_image(raw,TraceOptions(layer='strokes',ink_mode='magenta'),_diagnostic=lambda x:m.append(x.copy()))
repeat_svg=sha(res.svg.encode('utf8'))==first['svg_before_sha256']
(HERE/'verification.json').write_text(json.dumps({'cases':report,'independent_process_original_svg_repeat_P01_01':repeat_svg},indent=2),encoding='utf-8')
print(json.dumps({'cases':report,'independent_process_original_svg_repeat_P01_01':repeat_svg},indent=2))

