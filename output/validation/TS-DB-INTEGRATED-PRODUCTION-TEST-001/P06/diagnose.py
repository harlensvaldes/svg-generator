from pathlib import Path
import sys, json, hashlib, time, subprocess, platform, importlib.metadata
import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'.agents').is_dir() and (p/'.codex').is_dir())
sys.path.insert(0,str(ROOT))
from svg_generator.engine import convert_image
from svg_generator.models import TraceOptions
from dataclasses import asdict

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
source=HERE/'original-initial.png'
im=Image.open(source).convert('RGB')
a=np.asarray(im)
w,h=im.size
opts=TraceOptions(layer='strokes',ink_mode='magenta')
(HERE/'options.json').write_text(json.dumps(asdict(opts),indent=2),encoding='utf-8')
def diagnostic(mask):
    np.save(HERE/'real-mask.npy',mask)
    Image.fromarray(np.where(mask,0,255).astype('uint8')).save(HERE/'real-mask.png')
t=time.perf_counter()
result=convert_image(source.read_bytes(),opts,_diagnostic=diagnostic)
elapsed=time.perf_counter()-t
(HERE/'diagnostic-strokes.svg').write_text(result.svg,encoding='utf-8')
(HERE/'engine-report.json').write_text(json.dumps(result.report,indent=2),encoding='utf-8')
mask=np.load(HERE/'real-mask.npy')
y,x=np.where(mask)
colors,counts=np.unique(a.reshape(-1,3),axis=0,return_counts=True)
order=np.argsort(counts)[-12:][::-1]
metrics={'source_sha256':sha(source),'dimensions':[w,h],'requested_ratio':'9:16','obtained_ratio':f'{w}:{h}','exact_ratio':w*16==h*9,'ratio_cross_products':[w*16,h*9],'bbox_xywh':[int(x.min()),int(y.min()),int(x.max()-x.min()+1),int(y.max()-y.min()+1)],'margins_ltrb_px':[int(x.min()),int(y.min()),int(w-1-x.max()),int(h-1-y.max())],'target_margin_ltrb_px':[int(np.ceil(w*.05)),int(np.ceil(h*.05)),int(np.ceil(w*.05)),int(np.ceil(h*.05))],'pixel_counts':{'total':w*h,'exact_magenta':int(np.all(a==[255,0,255],axis=2).sum()),'exact_white':int(np.all(a==255,axis=2).sum()),'real_ink_mask':int(mask.sum())},'dominant_colors':[{'rgb':colors[i].tolist(),'count':int(counts[i])} for i in order],'extraction_wall_seconds':elapsed,'engine_elapsed_ms':result.report.get('elapsed_ms'),'engine_warnings':result.report.get('warnings')}
(HERE/'metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
versions={k:importlib.metadata.version(k) for k in ['Pillow','numpy','scipy','scikit-image']}
versions.update(python=sys.version,platform=platform.platform())
files=list((ROOT/'svg_generator').glob('*.py'))+[ROOT/'.agents/skills'/k/'SKILL.md' for k in ['formatos-boceto','trazostudio-magenta','validacion-boceto']]
files += [ROOT/'.agents/skills/trazostudio-magenta/references/common-prompt.md',ROOT/'.agents/skills/trazostudio-magenta/references/advanced-variant.md',HERE/'options.json']
(HERE/'provenance.json').write_text(json.dumps({'versions':versions,'files':{str(p.relative_to(ROOT)):sha(p) for p in files},'native_generator_geometry_support':'unknown: tool schema has prompt and transparency but no ratio parameter','graph_note':'graph project svg-generator points to older Auto-trace-svg path; current local files inspected directly before execution'},indent=2),encoding='utf-8')
svgname=(HERE/'diagnostic-strokes.svg').name
(HERE/'render.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0;width:{w}px;height:{h}px;background:white;overflow:hidden}}img{{display:block;width:{w}px;height:{h}px}}</style></head><body><img src="{svgname}"></body></html>',encoding='utf-8')
chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
args=[str(chrome),'--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--hide-scrollbars','--force-device-scale-factor=1',f'--user-data-dir={HERE / "renderer-profile"}',f'--window-size={w},{h}','--run-all-compositor-stages-before-draw','--virtual-time-budget=2000',f'--screenshot={HERE / "svg-render.png"}',(HERE/'render.html').as_uri()]
started=time.perf_counter()
try:
    proc=subprocess.run(args,capture_output=True,text=True,timeout=60)
    renderer={'args':args,'returncode':proc.returncode,'stdout':proc.stdout,'stderr':proc.stderr,'elapsed_seconds':time.perf_counter()-started,'version':subprocess.check_output([str(chrome),'--version'],text=True,timeout=10).strip() if False else 'installed Chrome; binary hash recorded','binary_sha256':sha(chrome)}
except Exception as e:
    renderer={'args':args,'error':str(e)}
render=HERE/'svg-render.png'
if render.exists():renderer['dimensions']=list(Image.open(render).size)
(HERE/'renderer.json').write_text(json.dumps(renderer,indent=2),encoding='utf-8')
regions={'face':(365,140,240,190),'grip':(300,370,145,185),'free-hand':(686,815,115,200),'boots':(214,1310,470,350),'leaf-left':(0,125,280,400)}
views=[]
for name,(cx,cy,cw,ch) in regions.items():
    for stage,path in [('original',source),('mask',HERE/'real-mask.png'),('render',render)]:
        if not path.exists():continue
        image=Image.open(path).convert('RGB')
        if image.size!=(w,h):continue
        crop=image.crop((cx,cy,cx+cw,cy+ch)).resize((cw*3,ch*3),Image.Resampling.NEAREST)
        out=HERE/f'{name}-{stage}-3x.png';crop.save(out)
        views.append({'name':name,'stage':stage,'source':path.name,'source_sha256':sha(path),'bbox_xywh':[cx,cy,cw,ch],'scale':3,'resampling':'nearest-neighbor','path':out.name})
im.resize((450,800),Image.Resampling.LANCZOS).save(HERE/'original-preview-450x800.png')
if render.exists():Image.open(render).resize((450,800),Image.Resampling.LANCZOS).save(HERE/'render-preview-450x800.png')
(HERE/'views.json').write_text(json.dumps(views,indent=2),encoding='utf-8')
print(json.dumps({'metrics':metrics,'renderer':{k:v for k,v in renderer.items() if k not in ['stderr','stdout','args']}}))
