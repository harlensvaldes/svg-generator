"""Diagnostic SVG rendering with installed Chrome; no source changes."""
from pathlib import Path
import subprocess, json, hashlib, shutil
from PIL import Image

HERE=Path(__file__).resolve().parent
chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
profile=(HERE/'renderer-profile').resolve()
assert profile.parent==HERE
log={'renderer':str(chrome),'viewport':[1254,1254],'device_scale_factor':1,'renders':[]}
for n in [1,2,3]:
    prefix=f'candidate-{n:02d}'
    source=(HERE/f'{prefix}-strokes.svg').resolve()
    dest=(HERE/f'{prefix}-render.png').resolve()
    args=[str(chrome),'--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--hide-scrollbars','--force-device-scale-factor=1','--window-size=1254,1254',f'--user-data-dir={profile}',f'--screenshot={dest}',source.as_uri()]
    run=subprocess.run(args,capture_output=True,text=True,timeout=50,creationflags=subprocess.CREATE_NO_WINDOW)
    (HERE/f'{prefix}-renderer.log').write_text(run.stdout+'\n'+run.stderr,encoding='utf-8')
    row={'id':prefix,'args':args,'returncode':run.returncode,'exists':dest.exists()}
    if dest.exists(): row.update({'dimensions':list(Image.open(dest).size),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
    log['renders'].append(row)
    (HERE/'rendering.json').write_text(json.dumps(log,indent=2),encoding='utf-8')
    print(row['id'],row['returncode'],row['exists'],flush=True)
assert profile.parent==HERE and str(profile).startswith(str(HERE))
try: shutil.rmtree(profile)
except OSError as error: print('Profile cleanup incomplete:',error,flush=True)
