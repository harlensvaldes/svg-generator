from pathlib import Path
import sys, json, hashlib, time, inspect, platform, importlib.metadata
from dataclasses import asdict
root = next(p for p in Path(__file__).resolve().parents if (p/'.agents').is_dir() and (p/'.codex').is_dir())
sys.path.insert(0,str(root))
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions
base=Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
src=base/'candidate-initial-original.png'; out=base/'diagnostic-initial';out.mkdir(exist_ok=True)
if (out/'extraction.json').exists(): raise SystemExit('Existing evidence protected; no rerun')
opts=TraceOptions(layer='strokes',ink_mode='magenta'); captured=[]
start=time.perf_counter();res=convert_image(src.read_bytes(),opts,_diagnostic=lambda m:captured.append(m.copy()));elapsed=1000*(time.perf_counter()-start)
mask=captured[0];np.save(out/'mask-real.npy',mask);Image.fromarray(np.where(mask,0,255).astype('uint8')).save(out/'mask-real.png')
# Write bytes to preserve the engine return exactly, without newline conversion.
(out/'extracted-engine-exact.svg').write_bytes(res.svg.encode('utf-8'))
(out/'engine-report.json').write_text(json.dumps(res.report,indent=2),encoding='utf-8')
im=Image.open(src);a=np.array(im.convert('RGB'));h,w=a.shape[:2];ys,xs=np.where(mask);bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
core=binary_erosion(mask,iterations=3);col,cnt=np.unique(a[core],axis=0,return_counts=True);idx=np.argsort(cnt)[-10:][::-1]
sample_points={'background':[20,20],'hood':[1000,600],'headlamp_near':[788,585],'headlamp_far':[1300,560],'windshield':[600,350],'door':[350,600],'front_tire':[540,795]}
measure={'source_sha256':sha(src),'dimensions':[w,h],'mode':im.mode,'aspect_ratio':f'{w}:{h}','ratio_exact_4_3':w*3==h*4,'bbox_mask_xyxy':bbox,'margins_px_LTRB':[bbox[0],bbox[1],w-bbox[2],h-bbox[3]],'margins_fraction_LTRB':[bbox[0]/w,bbox[1]/h,(w-bbox[2])/w,(h-bbox[3])/h],'experimental_margin_target_fraction':0.05,'margin_note':'Diagnostic real-magenta mask bbox, may omit faint unselected pixels; target is not pass/fail','exact_white_pixels':int(np.all(a==[255,255,255],axis=2).sum()),'exact_magenta_pixels':int(np.all(a==[255,0,255],axis=2).sum()),'total_pixels':w*h,'samples_rgb_xy':{k:{'xy':xy,'rgb':a[xy[1],xy[0]].tolist()} for k,xy in sample_points.items()},'eroded_ink_core_top_colors':[(col[i].tolist(),int(cnt[i])) for i in idx],'mask_pixels':int(mask.sum()),'extraction_elapsed_ms':elapsed}
(out/'measurements.json').write_text(json.dumps(measure,indent=2),encoding='utf-8')
meta={'source':src.name,'source_sha256':sha(src),'options':asdict(opts),'python':sys.version,'platform':platform.platform(),'engine_version':res.report.get('engine_version'),'dependencies':{p:importlib.metadata.version(p) for p in ['Pillow','numpy','scipy','scikit-image']},'code_hashes':{str(Path(m.__file__).resolve().relative_to(root)):sha(Path(m.__file__)) for n,m in list(sys.modules.items()) if n.startswith('svg_generator') and getattr(m,'__file__',None) and Path(m.__file__).suffix=='.py'},'contracts':{str(p.relative_to(root)):sha(p) for folder in ['formatos-boceto','trazostudio-magenta','validacion-boceto'] for p in (root/'.agents/skills'/folder).rglob('*.md')},'signature':str(inspect.signature(convert_image)),'elapsed_ms':elapsed,'mask_sha256':sha(out/'mask-real.npy'),'svg_sha256':sha(out/'extracted-engine-exact.svg'),'engine_report_svg_hash_matches':res.report['svg_sha256']==sha(out/'extracted-engine-exact.svg')}
(out/'extraction.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print(json.dumps(measure))
