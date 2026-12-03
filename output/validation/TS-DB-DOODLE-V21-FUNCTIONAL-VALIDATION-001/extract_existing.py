from pathlib import Path
import sys, json, hashlib, platform
from dataclasses import asdict
import importlib.metadata

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
import numpy as np
from PIL import Image
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions
from svg_generator.flat_color_regions import build_regions, RegionOptions

OUT=Path(__file__).resolve().parent
SOURCE=ROOT/'output/experiments/doodle-direction-20261203/v2.1/evaluation-01'
options=TraceOptions(ink_mode='magenta')
configuration={'options':asdict(options),'python':platform.python_version(),'executable':sys.executable,
 'packages':{p:importlib.metadata.version(p) for p in ['Pillow','numpy','scipy','scikit-image']},
 'pipeline_sources':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'svg_generator').glob('*.py')},
 'mask':'Captured by existing convert_image _diagnostic callback before extract_strokes; true=ink',
 'scope':'Only six existing V2.1 originals; no generative image calls, edits, parameter tuning or path removal by evaluator.'}
(OUT/'configuration.json').write_text(json.dumps(configuration,indent=2),encoding='utf-8')
expected={r['id']:r['sha256'] for r in json.loads((SOURCE/'measurements.json').read_text(encoding='utf-8'))}
summary=[]
for i in range(1,7):
 cid=f'V21-{i:02d}'; dest=OUT/cid;dest.mkdir(exist_ok=True)
 data=(SOURCE/(cid+'.png')).read_bytes()
 assert hashlib.sha256(data).hexdigest()==expected[cid]
 if (dest/'strokes.svg').exists(): raise FileExistsError(dest/'strokes.svg')
 masks=[]
 result=convert_image(data,options,_diagnostic=lambda m:masks.append(m.copy()))
 assert len(masks)==1
 np.save(dest/'engine-mask.npy',masks[0])
 Image.fromarray(np.where(masks[0],0,255).astype('uint8'),'L').save(dest/'engine-mask.png')
 (dest/'strokes.svg').write_text(result.svg,encoding='utf-8')
 (dest/'engine-report.json').write_text(json.dumps(result.report,indent=2),encoding='utf-8')
 (dest/'engine-strokes.json').write_text(json.dumps([dict(asdict(s),length=s.length) for s in result.strokes],indent=2),encoding='utf-8')
 regions=build_regions(data,RegionOptions())
 np.savez_compressed(dest/'original-regions.npz',labels=regions.labels,topology_labels=regions.topology_labels,protected=regions.protected,editable=regions.editable)
 (dest/'original-regions.json').write_text(json.dumps({'source_sha256':regions.source_sha256,'segmentation_hash':regions.segmentation_hash,'regions':[asdict(r) for r in regions.regions],'options':asdict(RegionOptions()),'engine':'svg_generator.flat_color_regions.build_regions; original unmodified'},indent=2),encoding='utf-8')
 summary.append({'id':cid,'source':str(SOURCE/(cid+'.png')),'source_sha256':expected[cid],'paths':len(result.strokes),'ink_pixels':int(masks[0].sum()),'regions':len(regions.regions),'warnings':result.report['warnings'],'engine_duplicate_paths_removed':result.report['duplicate_paths_removed'],'engine_short_paths_removed':result.report['short_paths_removed']})
 print(json.dumps(summary[-1]),flush=True)
(OUT/'extraction-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
