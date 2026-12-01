"""Probe two isolated Chromium render processes without disabling sandbox."""
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, subprocess, tempfile
from pathlib import Path
from PIL import Image

HERE=Path(__file__).resolve().parent
EDGE=Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
SVG=(HERE/'../TS-DB-DETERMINISTIC-FINALIZATION-001/P01-01/before.svg').resolve()

def render(n):
    with tempfile.TemporaryDirectory(prefix='render-',dir=HERE) as tmp:
        tmp=Path(tmp); html=tmp/'index.html'; out=tmp/'render.png'
        # Copying the already archived SVG makes file access independent of profiles.
        (tmp/'input.svg').write_bytes(SVG.read_bytes())
        html.write_text('<style>html,body{margin:0;background:white}img{display:block;width:1254px;height:1254px}</style><img src="input.svg">',encoding='utf8')
        args=[str(EDGE),'--headless=new','--disable-gpu','--in-process-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--hide-scrollbars','--force-device-scale-factor=1','--run-all-compositor-stages-before-draw','--virtual-time-budget=2000',f'--user-data-dir={tmp / "profile"}','--window-size=1254,1254',f'--screenshot={out}',html.as_uri()]
        try:
            p=subprocess.run(args,capture_output=True,text=True,timeout=45)
            result={'session':n,'returncode':p.returncode,'stderr_tail':p.stderr[-1800:],'sandbox_disabling_flags':False,'profile':str(tmp/'profile')}
            if out.exists():
                result.update(sha256=hashlib.sha256(out.read_bytes()).hexdigest(),size=list(Image.open(out).size))
            return result
        except subprocess.TimeoutExpired:
            return {'session':n,'timeout_seconds':45,'sandbox_disabling_flags':False}

with ThreadPoolExecutor(max_workers=2) as pool:
    runs=list(pool.map(render,range(2)))
(HERE/'renderer-sandbox-probe.json').write_text(json.dumps({'binary':str(EDGE),'svg_sha256':hashlib.sha256(SVG.read_bytes()).hexdigest(),'runs':runs},indent=2),encoding='utf8')
print(json.dumps(runs,indent=2))
