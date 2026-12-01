from pathlib import Path
import json,subprocess,time
from PIL import Image
HERE=Path(__file__).resolve().parent
previous=json.loads((HERE/'renderer.json').read_text(encoding='utf-8'))
args=[x for x in previous['args'] if not x.startswith('--user-data-dir=')]
args.insert(1,'--in-process-gpu')
args.insert(1,'--disable-gpu-sandbox')
args.insert(1,'--no-sandbox')
args.insert(1,f'--user-data-dir={HERE / "renderer-profile-2"}')
t=time.perf_counter()
try:
    p=subprocess.run(args,capture_output=True,text=True,timeout=45)
    out={'args':args,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'elapsed_seconds':time.perf_counter()-t,'product_version':'158.0.8127.89','binary_sha256':previous['binary_sha256']}
except Exception as e:out={'args':args,'error':str(e)}
render=HERE/'svg-render.png'
if render.exists():
    im=Image.open(render)
    out['dimensions']=list(im.size)
    im.resize((450,800),Image.Resampling.LANCZOS).save(HERE/'render-preview-450x800.png')
    views=json.loads((HERE/'views.json').read_text(encoding='utf-8'))
    for v in [v for v in views if v['stage']=='original']:
        x,y,w,h=v['bbox_xywh']
        im.crop((x,y,x+w,y+h)).resize((w*3,h*3),Image.Resampling.NEAREST).save(HERE/f'{v["name"]}-render-3x.png')
    out['crop_operation']='same original/mask regions, 3x nearest neighbor; native viewport 941x1672'
(HERE/'renderer-retry.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k not in ['stderr','stdout','args']}))
