from pathlib import Path
import sys,json,hashlib
root=next(p for p in Path(__file__).resolve().parents if (p/'.agents').is_dir() and (p/'.codex').is_dir());sys.path.insert(0,str(root))
import numpy as np
from scipy.ndimage import label
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions
base=Path(__file__).resolve().parent;out=base/'diagnostic-initial'
captured=[];res=convert_image((base/'candidate-initial-original.png').read_bytes(),TraceOptions(layer='strokes',ink_mode='magenta'),_diagnostic=lambda m:captured.append(m.copy()))
# Declare excluded variable report field before comparison; retain complete first report.
excluded=['elapsed_ms'];old=json.loads((out/'engine-report.json').read_text());new=res.report.copy()
for k in excluded:old.pop(k,None);new.pop(k,None)
repeat={'excluded_report_fields':excluded,'mask_array_equal':bool(np.array_equal(captured[0],np.load(out/'mask-real.npy'))),'svg_bytes_equal':res.svg.encode('utf-8')==(out/'extracted-engine-exact.svg').read_bytes(),'report_equal_except_declared_runtime':old==new,'repeat_engine_elapsed_ms':res.report['elapsed_ms']}
(out/'reproducibility.json').write_text(json.dumps(repeat,indent=2),encoding='utf-8')
points={'headlamp_near':[788,585],'headlamp_far':[1300,560],'windshield':[600,350],'door':[350,600],'front_hub':[585,765],'rear_hub':[162,690]}
m=np.load(out/'mask-real.npy');labels,n=label(~m,structure=np.array([[0,1,0],[1,1,1],[0,1,0]]));bg=int(labels[0,0]);samples={k:{'xy':xy,'label':int(labels[xy[1],xy[0]]),'background_connected':bool(labels[xy[1],xy[0]]==bg),'on_ink':bool(m[xy[1],xy[0]])} for k,xy in points.items()}
(out/'surface-samples.json').write_text(json.dumps({'source':'mask-real.npy','source_sha256':hashlib.sha256((out/'mask-real.npy').read_bytes()).hexdigest(),'connectivity':4,'samples':samples,'scope':'Diagnostic point samples and effective mask closures only; not exhaustive surface map and not coloring E2E'},indent=2),encoding='utf-8')
print(json.dumps({'reproducibility':repeat,'surface_samples':samples}))
