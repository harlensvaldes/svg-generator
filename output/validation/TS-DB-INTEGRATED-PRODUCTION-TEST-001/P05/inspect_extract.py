"""P05 diagnostics. Does not modify source images, engine, or contracts."""
from pathlib import Path
import sys, json, hashlib, time, inspect, platform
from dataclasses import asdict
from importlib.metadata import version
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / '.agents').is_dir() and (p / '.codex').is_dir())
sys.path.insert(0, str(ROOT))
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

options = TraceOptions(layer='strokes', ink_mode='magenta')
environment = {
    'python': platform.python_version(),
    'dependencies': {p: version(p) for p in ['Pillow', 'numpy', 'scipy', 'scikit-image']},
    'convert_image_signature': str(inspect.signature(convert_image)),
    'options': asdict(options),
    'engine_sources': {str(p.relative_to(ROOT)): sha(p) for p in sorted((ROOT/'svg_generator').rglob('*.py'))},
    'contracts': {str(p.relative_to(ROOT)): sha(p) for s in ['formatos-boceto','trazostudio-magenta','validacion-boceto'] for p in sorted((ROOT/'.agents/skills'/s).rglob('*.md'))},
}
(HERE/'environment.json').write_text(json.dumps(environment, indent=2), encoding='utf-8')
for variant in ['basic', 'advanced']:
    source = HERE/f'dragon-{variant}-original.png'
    im = Image.open(source).convert('RGBA')
    arr = np.asarray(im)
    rgb = arr[:,:,:3]
    white = np.all(rgb == 255, axis=2)
    magenta = np.all(rgb == [255,0,255], axis=2)
    line = (rgb[:,:,0] > 170) & (rgb[:,:,2] > 170) & (rgb[:,:,1] < 180)
    ys,xs = np.where(line)
    colors,counts=np.unique(rgb.reshape(-1,3), axis=0, return_counts=True)
    idx=np.argsort(counts)[-12:][::-1]
    metrics={
        'source_sha256': sha(source), 'width': im.width, 'height': im.height,
        'aspect_ratio':'1:1' if im.width==im.height else f'{im.width}:{im.height}',
        'alpha_min':int(arr[:,:,3].min()), 'alpha_max':int(arr[:,:,3].max()),
        'exact_white_pixels':int(white.sum()), 'exact_magenta_pixels':int(magenta.sum()),
        'other_rgb_pixels':int((~white & ~magenta).sum()),
        'top_colors':[{'rgb':c.tolist(),'pixels':int(n)} for c,n in zip(colors[idx],counts[idx])],
        'diagnostic_ink_bbox_xywh':[int(xs.min()),int(ys.min()),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1)],
        'margins_px':{'left':int(xs.min()),'top':int(ys.min()),'right':int(im.width-1-xs.max()),'bottom':int(im.height-1-ys.max())},
        'bbox_selector':'R>170,B>170,G<180; diagnostic only, no source modification',
    }
    (HERE/f'{variant}-pixels.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
    # Exact same image space and nearest-neighbor views for localized comparisons.
    box=(260,190,360,245)
    crop=im.crop((box[0],box[1],box[0]+box[2],box[1]+box[3]))
    crop.resize((box[2]*3,box[3]*3),Image.Resampling.NEAREST).save(HERE/f'{variant}-original-head-3x.png')
    im.resize((627,627),Image.Resampling.LANCZOS).save(HERE/f'{variant}-original-global-627.png')
    actual_masks=[]
    started=time.perf_counter()
    result=convert_image(source.read_bytes(),options,_diagnostic=lambda m:actual_masks.append(m.copy()))
    elapsed=time.perf_counter()-started
    (HERE/f'{variant}-extraction.svg').write_text(result.svg,encoding='utf-8')
    (HERE/f'{variant}-engine-report.json').write_text(json.dumps(result.report,indent=2),encoding='utf-8')
    mask=actual_masks[-1]
    np.save(HERE/f'{variant}-actual-mask.npy',mask)
    mask_im=Image.fromarray(np.where(mask,0,255).astype('uint8'),'L')
    mask_im.save(HERE/f'{variant}-actual-mask.png')
    mask_im.resize((627,627),Image.Resampling.LANCZOS).save(HERE/f'{variant}-mask-global-627.png')
    mask_im.crop((box[0],box[1],box[0]+box[2],box[1]+box[3])).resize((box[2]*3,box[3]*3),Image.Resampling.NEAREST).save(HERE/f'{variant}-mask-head-3x.png')
    summary={'variant':variant,'wall_elapsed_seconds':elapsed,'engine_elapsed_ms':result.report['elapsed_ms'],'source_sha256':sha(source),'svg_sha256':sha(HERE/f'{variant}-extraction.svg'),'actual_mask_npy_sha256':sha(HERE/f'{variant}-actual-mask.npy'),'mask_shape':list(mask.shape),'mask_callback_count':len(actual_masks),'head_crop':{'xywh':box,'factor':3,'resampling':'NEAREST'},'global_view':{'size':[627,627],'resampling':'LANCZOS','source_preserved':True}}
    (HERE/f'{variant}-technical.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary),flush=True)
