from pathlib import Path
import sys,json,time,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'.agents').is_dir() and (p/'.codex').is_dir())
sys.path.insert(0,str(ROOT))
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions
options=json.loads((HERE/'options.json').read_text(encoding='utf-8'))
first_report=json.loads((HERE/'engine-report.json').read_text(encoding='utf-8'))
# Fixed before rerun: only elapsed_ms excluded from stable report comparison.
def canonical(report):return {k:v for k,v in report.items() if k!='elapsed_ms'}
captures=[]
t=time.perf_counter()
repeat=convert_image((HERE/'original-initial.png').read_bytes(),TraceOptions(**options),_diagnostic=lambda m:captures.append(m.copy()))
elapsed=time.perf_counter()-t
(HERE/'repeat-engine-report.json').write_text(json.dumps(repeat.report,indent=2),encoding='utf-8')
(HERE/'repeat-diagnostic-strokes.svg').write_text(repeat.svg,encoding='utf-8')
np.save(HERE/'repeat-real-mask.npy',captures[0])
result={'configuration':'options.json','excluded_variable_report_keys':['elapsed_ms'],'source_sha256':hashlib.sha256((HERE/'original-initial.png').read_bytes()).hexdigest(),'same_mask':bool(np.array_equal(captures[0],np.load(HERE/'real-mask.npy'))),'same_svg':repeat.svg==(HERE/'diagnostic-strokes.svg').read_text(encoding='utf-8'),'same_canonical_report':canonical(repeat.report)==canonical(first_report),'repeat_wall_seconds':elapsed}
(HERE/'repeat-check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
