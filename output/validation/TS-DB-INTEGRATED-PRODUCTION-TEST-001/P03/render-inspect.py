from pathlib import Path
import json, hashlib, subprocess, sys
from PIL import Image
base = Path(__file__).resolve().parent
chrome = Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
for i in ('01','02'):
    d = base / f'candidate-{i}-diagnostic'
    src = base / f'candidate-{i}-original.png'
    im = Image.open(src)
    w,h = im.size
    html = d/'render-source.html'
    html.write_text('<!doctype html><html><body style="margin:0;background:white;overflow:hidden"><img src="extracted-engine-exact.svg" style="position:absolute;left:0;top:0;width:'+str(w)+'px;height:'+str(h)+'px"></body></html>',encoding='utf-8')
    render = d/'svg-render-chrome-exact.png'
    args = [str(chrome),'--headless=new','--no-sandbox','--disable-gpu','--disable-software-rasterizer','--hide-scrollbars','--force-device-scale-factor=1',f'--window-size={w},{h}',f'--user-data-dir={base / ("chrome-render-cpu-"+i)}',f'--screenshot={render}',html.as_uri()]
    p = subprocess.run(args,capture_output=True,text=True,timeout=60,creationflags=0x08000000)
    (d/'render-exact-log.txt').write_text(p.stdout+'\n'+p.stderr,encoding='utf-8')
    assert render.exists(), (p.returncode,p.stderr)
    ims=[Image.open(q).convert('RGB') for q in (src,d/'mask-real.png',render)]
    assert all(v.size==(w,h) for v in ims), [v.size for v in ims]
    sheet=Image.new('RGB',(1881,627),'white')
    for n,v in enumerate(ims): sheet.paste(v.resize((627,627),Image.Resampling.NEAREST),(627*n,0))
    sheet.save(d/'global-comparison-exact.png')
    views=[]
    for name,box in [('upper-spires',(450,0,830,355)),('gallery',(140,630,360,925)),('door',(640,970,910,1254)),('central-windows',(540,330,745,575))]:
        x0,y0,x1,y1=box; cw=(x1-x0)*2; ch=(y1-y0)*2
        sheet=Image.new('RGB',(cw*3,ch),'white')
        for n,v in enumerate(ims): sheet.paste(v.crop(box).resize((cw,ch),Image.Resampling.NEAREST),(cw*n,0))
        fn=name+'-comparison-exact-2x.png';sheet.save(d/fn)
        views.append({'file':fn,'box_xywh':[x0,y0,x1-x0,y1-y0],'scale':2,'resampling':'NEAREST','source_order':['original','mask_real','svg_render']})
    meta={'renderer':'Google Chrome headless new, local installed executable','renderer_executable':str(chrome),'args':args,'viewport':[w,h],'device_scale_factor':1,'render_dimensions':ims[2].size,'source_hashes':{str(q.name):sha(q) for q in (src,d/'mask-real.png',d/'extracted-engine-exact.svg',render)},'global_scale':0.5,'global_resampling':'NEAREST','crops':views}
    (d/'inspection-views-exact.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print(json.dumps({'candidate':i,'render':str(render),'dimensions':ims[2].size,'returncode':p.returncode}))
