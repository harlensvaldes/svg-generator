from pathlib import Path
import json,subprocess
O=Path(__file__).resolve().parent
entries=json.loads((O/'final-inputs.json').read_text())
logs=[]
for e in entries:
 f=O/'technical'/e['id']/e['variant']; dest=f/'svg-preview.png'
 if dest.exists(): continue
 svg=f/'run-1/strokes.svg'
 if not svg.exists(): continue
 row=json.loads((f/'results.json').read_text()); rgb=row['original']
 profile=O/'renderer-profiles'/(e['id']+'-'+e['variant']); profile.mkdir(parents=True,exist_ok=True)
 cmd=['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-crash-reporter','--hide-scrollbars','--force-device-scale-factor=1','--default-background-color=ffffffff',f'--window-size={rgb["width"]},{rgb["height"]}','--user-data-dir='+str(profile),'--screenshot='+str(dest),svg.as_uri()]
 try:
  r=subprocess.run(cmd,capture_output=True,timeout=40,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  logs.append({'id':e['id'],'variant':e['variant'],'returncode':r.returncode,'exists':dest.exists(),'stderr':r.stderr.decode(errors='replace')})
 except Exception as ex: logs.append({'id':e['id'],'variant':e['variant'],'error':str(ex)})
previous=json.loads((O/'render-native-log.json').read_text()) if (O/'render-native-log.json').exists() else []
(O/'render-native-log.json').write_text(json.dumps(previous+logs,indent=2))
print(logs)
