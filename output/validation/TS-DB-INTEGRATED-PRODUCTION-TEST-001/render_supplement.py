import json,subprocess,hashlib,time
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent
D=R/'controller-supplement-P04'
D.mkdir(exist_ok=True)
svg=R/'P04/diagnostic-initial/extracted-engine-exact.svg'
out=D/'svg-render.png'
page=D/'render.html'
page.write_text('<!doctype html><style>html,body{margin:0;padding:0;background:white;overflow:hidden}img{display:block;width:1448px;height:1086px}</style><img src="'+svg.as_uri()+'">',encoding='utf-8')
base=json.loads((R/'P06/renderer-retry.json').read_text(encoding='utf-8'))
args=[x for x in base['args'] if not x.startswith(('--user-data-dir=','--window-size=','--screenshot=','file:'))]
args.extend([f'--user-data-dir={D/"profile"}','--window-size=1448,1086',f'--screenshot={out}',page.as_uri()])
t=time.perf_counter()
p=subprocess.run(args,capture_output=True,text=True,timeout=45)
record={'operator':'root controller; post-assignment supplement, not specialist evidence','args':args,'returncode':p.returncode,'stderr':p.stderr,'elapsed_seconds':time.perf_counter()-t,'source_svg_sha256':hashlib.sha256(svg.read_bytes()).hexdigest(),'renderer_version':base['product_version'],'renderer_binary_sha256':base['binary_sha256']}
if out.exists():
    im=Image.open(out)
    record['render_dimensions']=list(im.size)
    record['render_sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
    src=Image.open(R/'P04/candidate-initial-original.png').convert('RGB')
    mask=Image.open(R/'P04/diagnostic-initial/mask-real.png').convert('RGB')
    for name,box in [('handle',(230,475,335,548)),('front',(870,380,1425,830))]:
        panels=[x.crop(box) for x in (src,mask,im.convert('RGB'))]
        w,h=panels[0].size
        canvas=Image.new('RGB',(3*w,h),'white')
        for i,v in enumerate(panels):canvas.paste(v,(i*w,0))
        canvas.resize((6*w,2*h),Image.Resampling.NEAREST).save(D/(name+'-comparison-2x.png'))
(D/'renderer.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in record.items() if k not in ('args','stderr')}))
if p.returncode or not out.exists():raise SystemExit(1)
