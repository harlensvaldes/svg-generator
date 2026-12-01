from pathlib import Path
import sys,json,hashlib
from PIL import Image
import numpy as np
root=Path.cwd();sys.path.insert(0,str(root))
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions
base=root/'output/validation/TS-DB-INTEGRATED-PRODUCTION-TEST-001/P01';out=base/'candidate-02-diagnostic';capt=[]
res=convert_image((base/'candidate-02-original.png').read_bytes(),TraceOptions(layer='strokes',ink_mode='magenta'),_diagnostic=lambda m:capt.append(m.copy()))
old_report=json.loads((out/'engine-report.json').read_text());new_report=res.report.copy()
# Declared before comparison: runtime is the sole intentionally unstable report field.
old_report.pop('elapsed_ms',None);new_report.pop('elapsed_ms',None)
repeat={'excluded_report_fields':['elapsed_ms'],'mask_array_equal':bool(np.array_equal(capt[0],np.load(out/'mask-real.npy'))),'svg_bytes_equal':res.svg.encode('utf-8')==(out/'extracted-engine-exact.svg').read_bytes(),'report_equal_except_declared_runtime':old_report==new_report,'repeat_elapsed_ms':res.report['elapsed_ms']}
(out/'reproducibility.json').write_text(json.dumps(repeat,indent=2),encoding='utf-8')
for i in ['01','02']:
 d=base/f'candidate-{i}-diagnostic';im=np.array(Image.open(d/'svg-render-playwright-exact.png').convert('RGB'));mask=np.load(d/'mask-real.npy')
 from scipy.ndimage import label
 sets={'mask':mask,'render':im[:,:,0]<128};points={'pupil_left':[530,405],'pupil_right':[718,405],'nose':[627,460],'chest_panel':[627,780],'glove_raised':[970,590],'tail':[117,900]};checks={}
 for name,m in sets.items():
  labels,n=label(~m,structure=np.array([[0,1,0],[1,1,1],[0,1,0]]));bg=int(labels[0,0]);checks[name]={k:{'xy':xy,'background_connected':bool(labels[xy[1],xy[0]]==bg),'on_ink':bool(m[xy[1],xy[0]])} for k,xy in points.items()}
 (d/'surface-samples.json').write_text(json.dumps({'connectivity':4,'render_ink_diagnostic_threshold':'R<128 for black render only; not a conformance color tolerance','samples':checks,'limitations':'Point samples support specified cavities only; not exhaustive region segmentation and not colorist verification'},indent=2),encoding='utf-8')
print(json.dumps(repeat))
