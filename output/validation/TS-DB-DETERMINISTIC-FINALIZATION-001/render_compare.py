from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess, hashlib, json, tempfile
from PIL import Image, ImageChops

HERE=Path(__file__).resolve().parent
chrome=Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
case=HERE/'P01-01'
def render(stage):
    out=case/f'{stage}-render.png'
    html=case/f'{stage}-render.html'
    html.write_text(f'<style>html,body{{margin:0;background:white}}img{{display:block;width:1254px;height:1254px}}</style><img src="{stage}.svg">',encoding='utf-8')
    with tempfile.TemporaryDirectory(prefix='profile-',dir=HERE) as profile:
        args=[str(chrome),'--no-sandbox','--disable-gpu-sandbox','--in-process-gpu','--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--hide-scrollbars','--force-device-scale-factor=1','--run-all-compositor-stages-before-draw','--virtual-time-budget=2000',f'--user-data-dir={profile}','--window-size=1254,1254',f'--screenshot={out}',html.as_uri()]
        p=subprocess.run(args,capture_output=True,text=True,timeout=60)
        return {'stage':stage,'returncode':p.returncode,'stderr':p.stderr[-1500:],'profile':profile,'exists':out.exists()}
with ThreadPoolExecutor(max_workers=2) as pool:
    results=list(pool.map(render,['before','after']))
if all(r['returncode']==0 and r['exists'] for r in results):
    a=Image.open(case/'before-render.png').convert('RGB'); b=Image.open(case/'after-render.png').convert('RGB')
    diff=ImageChops.difference(a,b); diff.save(case/'render-difference.png')
    results.append({'dimensions':[a.size,b.size],'different_pixels':sum(1 for p in diff.getdata() if p!=(0,0,0)),'before_sha256':hashlib.sha256((case/'before-render.png').read_bytes()).hexdigest(),'after_sha256':hashlib.sha256((case/'after-render.png').read_bytes()).hexdigest()})
(HERE/'renderer-check.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results))
