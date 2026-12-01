"""P02 diagnostic only: preserve rasters; use installed engine without edits."""
from pathlib import Path
import sys, json, hashlib, platform, importlib.metadata, time
from dataclasses import asdict
from collections import Counter
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

options = TraceOptions(layer='strokes', ink_mode='magenta')
manifest = {'root': str(ROOT), 'python': sys.version, 'platform': platform.platform(),
    'options': asdict(options), 'packages': {p: importlib.metadata.version(p) for p in ['Pillow','numpy','scipy','scikit-image']},
    'engine_hashes': {str(p.relative_to(ROOT)): sha(p) for p in sorted((ROOT/'svg_generator').rglob('*.py'))},
    'contract_hashes': {str(p.relative_to(ROOT)): sha(p) for folder in ['formatos-boceto','trazostudio-magenta','validacion-boceto'] for p in sorted((ROOT/'.agents/skills'/folder).rglob('*.md'))},
    'candidates': []}
for n in [1,2,3]:
    prefix = f'candidate-{n:02d}'
    source = HERE/f'{prefix}-original.png'
    raw = source.read_bytes()
    im = Image.open(source).convert('RGBA')
    rgba = np.asarray(im); rgb = rgba[:,:,:3]
    colors = Counter(map(tuple,rgb.reshape(-1,3)))
    chromatic = (rgb[:,:,0]>150)&(rgb[:,:,1]<100)&(rgb[:,:,2]>150)
    chroma = Counter(map(tuple,rgb[chromatic]))
    row = {'id':prefix,'source':source.name,'sha256':sha(source),'dimensions':list(im.size),
        'ratio':'1:1','alpha_min':int(rgba[:,:,3].min()),'alpha_max':int(rgba[:,:,3].max()),
        'exact_white_pixels':int(np.all(rgb==255,axis=2).sum()),'exact_magenta_pixels':int(np.all(rgb==[255,0,255],axis=2).sum()),
        'total_pixels':int(rgb.shape[0]*rgb.shape[1]),
        'dominant_colors':[[list(map(int,k)),v] for k,v in colors.most_common(8)],
        'dominant_ink_colors':[[list(map(int,k)),v] for k,v in chroma.most_common(8)]}
    def diagnostic(mask):
        np.save(HERE/f'{prefix}-mask.npy',mask)
        Image.fromarray(np.where(mask,0,255).astype('uint8')).save(HERE/f'{prefix}-mask.png')
        ys,xs=np.where(mask)
        row['mask_bbox_xywh']=[int(xs.min()),int(ys.min()),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1)]
        row['margins_pixels_LTRB']=[int(xs.min()),int(ys.min()),int(mask.shape[1]-1-xs.max()),int(mask.shape[0]-1-ys.max())]
        row['margins_percent_LTRB']=[round(row['margins_pixels_LTRB'][i]/(mask.shape[1] if i%2==0 else mask.shape[0])*100,4) for i in range(4)]
    started=time.perf_counter()
    result=convert_image(raw, options, _diagnostic=diagnostic)
    row['wall_elapsed_ms']=round((time.perf_counter()-started)*1000,3)
    (HERE/f'{prefix}-strokes.svg').write_text(result.svg,encoding='utf-8')
    (HERE/f'{prefix}-engine-report.json').write_text(json.dumps(result.report,indent=2,ensure_ascii=False),encoding='utf-8')
    row['engine_elapsed_ms']=result.report['elapsed_ms']
    row['path_count']=result.report['path_count']
    row['svg_sha256']=sha(HERE/f'{prefix}-strokes.svg')
    row['mask_sha256']=sha(HERE/f'{prefix}-mask.npy')
    manifest['candidates'].append(row)
    (HERE/'processing.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'id':prefix,'elapsed_ms':row['engine_elapsed_ms'],'path_count':row['path_count'],'bbox':row['mask_bbox_xywh']}),flush=True)
