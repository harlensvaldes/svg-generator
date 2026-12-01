from pathlib import Path
import sys,json,hashlib
root=next(p for p in Path(__file__).resolve().parents if (p/'.agents').is_dir() and (p/'.codex').is_dir())
sys.path.insert(0,str(root))
import numpy as np
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions
base=Path(__file__).resolve().parent
for i in ('01','02'):
    d=base/f'candidate-{i}-diagnostic';capt=[]
    res=convert_image((base/f'candidate-{i}-original.png').read_bytes(),TraceOptions(layer='strokes',ink_mode='magenta'),_diagnostic=lambda m:capt.append(m.copy()))
    # Declared before comparison: runtime is the sole intentionally unstable report field.
    old=json.loads((d/'engine-report.json').read_text());new=res.report.copy()
    old.pop('elapsed_ms',None);new.pop('elapsed_ms',None)
    exact=res.svg.encode('utf-8');(d/'extracted-engine-exact.svg').write_bytes(exact)
    exported=(d/'extracted.svg').read_bytes()
    repeat={'excluded_report_fields':['elapsed_ms'],'mask_array_equal':bool(np.array_equal(capt[0],np.load(d/'mask-real.npy'))),'svg_exact_hash_matches_first_engine_report':hashlib.sha256(exact).hexdigest()==old['svg_sha256'],'exported_crlf_equivalent_to_engine_exact':exported.replace(b'\r\n',b'\n')==exact,'report_equal_except_declared_runtime':old==new,'repeat_elapsed_ms':res.report['elapsed_ms'],'svg_exact_sha256':hashlib.sha256(exact).hexdigest(),'note':'Initial extracted.svg is a Windows CRLF text export; exact engine bytes retained separately. Geometry is unchanged.'}
    (d/'repeat-engine-report.json').write_text(json.dumps(res.report,indent=2),encoding='utf-8')
    (d/'reproducibility.json').write_text(json.dumps(repeat,indent=2),encoding='utf-8')
    print(json.dumps({'candidate':i,**repeat}))
