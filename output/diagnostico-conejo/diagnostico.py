from pathlib import Path
from dataclasses import asdict
import json, hashlib, sys, importlib.metadata
import numpy as np
from PIL import Image
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions
out=Path('output/diagnostico-conejo')
source=Path('conejo-cocinero-basico.png')
opts=TraceOptions(layer='strokes',ink_mode='magenta')
def capture(mask):
    Image.fromarray((np.asarray(mask,dtype=np.uint8)*255)).save(out/'mascara.png')
r=convert_image(source.read_bytes(),opts,_diagnostic=capture)
(out/'trazado.svg').write_text(r.svg,encoding='utf-8')
(out/'informe.json').write_text(json.dumps(r.report,indent=2,ensure_ascii=False),encoding='utf-8')
meta={'python':sys.version,'packages':{x:importlib.metadata.version(x) for x in ['numpy','Pillow','scipy','scikit-image']},'options':asdict(opts),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'code_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('svg_generator').glob('*.py')}}
(out/'metadatos.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print('done',r.width,r.height, 'warnings',r.warnings)
