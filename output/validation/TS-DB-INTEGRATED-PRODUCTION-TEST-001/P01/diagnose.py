from pathlib import Path
import sys,json,time,hashlib,inspect,importlib.metadata,platform
root=next(p for p in Path.cwd().resolve().parents if (p/'.agents').is_dir() and (p/'.codex').is_dir()) if not (Path.cwd()/'.agents').is_dir() else Path.cwd().resolve()
sys.path.insert(0,str(root))
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion
from dataclasses import asdict
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions
base=root/'output/validation/TS-DB-INTEGRATED-PRODUCTION-TEST-001/P01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
options=TraceOptions(layer='strokes',ink_mode='magenta')
for src in sorted(base.glob('candidate-*-original.png')):
 out=base/src.name.replace('-original.png','-diagnostic');out.mkdir(exist_ok=True)
 if (out/'extraction.json').exists():continue
 im=Image.open(src);a=np.array(im.convert('RGB'));h,w=a.shape[:2]
 capt=[];start=time.perf_counter();res=convert_image(src.read_bytes(),options,_diagnostic=lambda m:capt.append(m.copy()));elapsed=(time.perf_counter()-start)*1000
 mask=capt[0];Image.fromarray(np.where(mask,0,255).astype('uint8')).save(out/'mask-real.png');np.save(out/'mask-real.npy',mask)
 (out/'extracted.svg').write_text(res.svg,encoding='utf-8');(out/'engine-report.json').write_text(json.dumps(res.report,indent=2),encoding='utf-8')
 ys,xs=np.where(mask);bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
 core=binary_erosion(mask,iterations=3);col,cnt=np.unique(a[core],axis=0,return_counts=True);idx=np.argsort(cnt)[-10:][::-1]
 measurements={'source_sha256':sha(src),'source_file':src.name,'dimensions':[w,h],'mode':im.mode,'ratio_exact_1_1':w==h,'bbox_mask_xyxy':bbox,'margins_px_LTRB':[bbox[0],bbox[1],w-bbox[2],h-bbox[3]],'margin_target_fraction':0.05,'margin_note':'experimental target only; mask bbox excludes any unselected very faint pixels','exact_white_pixels':int(np.all(a==[255,255,255],axis=2).sum()),'exact_magenta_pixels':int(np.all(a==[255,0,255],axis=2).sum()),'total_pixels':w*h,'samples_rgb_xy':{str(xy):a[xy[1],xy[0]].tolist() for xy in [(0,0),(627,780),(530,405),(718,405),(627,460)]},'eroded_ink_core_top_colors':[(col[i].tolist(),int(cnt[i])) for i in idx],'extraction_elapsed_ms':elapsed}
 (out/'measurements.json').write_text(json.dumps(measurements,indent=2),encoding='utf-8')
 meta={'source':src.name,'source_sha256':sha(src),'options':asdict(options),'python':sys.version,'platform':platform.platform(),'engine_version':res.report.get('engine_version'),'dependencies':{p:importlib.metadata.version(p) for p in ['Pillow','numpy','scipy','scikit-image']},'code_hashes':{str(Path(m.__file__).resolve().relative_to(root)):sha(Path(m.__file__)) for n,m in list(sys.modules.items()) if n.startswith('svg_generator') and getattr(m,'__file__',None) and Path(m.__file__).suffix=='.py'},'contracts':{str(p.relative_to(root)):sha(p) for p in [root/'.agents/skills/formatos-boceto/SKILL.md',root/'.agents/skills/formatos-boceto/README.md',root/'.agents/skills/trazostudio-magenta/SKILL.md',root/'.agents/skills/validacion-boceto/SKILL.md']},'signature':str(inspect.signature(convert_image)),'elapsed_ms':elapsed,'mask_sha256':sha(out/'mask-real.npy'),'svg_sha256':sha(out/'extracted.svg')}
 (out/'extraction.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
 print(json.dumps(measurements))
