from pathlib import Path
import json,base64
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent
source=out.parents[2]/'outputs/dragon-avanzado/dragon-plano-celshading.png'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True);page=b.new_page(viewport={'width':1800,'height':1150})
    page.goto('http://127.0.0.1:8765')
    page.locator('#file-input').set_input_files(str(source));page.wait_for_function('state.width===1774 && state.file')
    page.locator('#ink-mode').select_option('magenta')
    page.locator('[data-editor-mode="color"]').click()
    page.locator('#color-fill-under-ink').check()
    # This is the user's margin setting, without inserting an extra analysis.
    page.locator('#generate').click()
    page.wait_for_function('state.result && !document.querySelector("#processing-dialog").open',timeout=120000)
    page.locator('[data-editor-mode="color"]').click()
    page.locator('#color-groups-inset').select_option('0')
    page.screenshot(path=str(out/'user-settings-before-analysis-ui.png'))
    evidence=page.evaluate('''() => ({hasGroups:!!colorGroups,fill:document.querySelector('#color-fill-under-ink').checked,
      inset:document.querySelector('#color-groups-inset').value,above:document.querySelector('#color-groups-above').checked,
      layers:['view-color','view-color-groups','editor-stroke-canvas'].map(id=>{const e=document.getElementById(id),s=getComputedStyle(e);return {id,display:s.display,z:s.zIndex,visibility:s.visibility}})})''')
    (out/'before-analysis.json').write_text(json.dumps(evidence,indent=2))
    for filled in [0,1]:
      for above in [False,True]:
        svg=(out/f'fill-{filled}-raw-trazos.svg').read_text(encoding='utf-8')
        color=base64.b64encode((out/f'fill-{filled}-raw-color.png').read_bytes()).decode()
        result=page.evaluate('''async ({svg,color,above})=>{
          const load=async u=>{const i=new Image();i.src=u;await i.decode();return i};
          const [s,c]=await Promise.all([load(URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}))),load('data:image/png;base64,'+color)]);
          const canvas=document.createElement('canvas');canvas.width=c.width;canvas.height=c.height;const x=canvas.getContext('2d');
          for(const i of (above?[s,c]:[c,s])) x.drawImage(i,0,0);
          return canvas.toDataURL('image/png').split(',')[1];
        }''',{'svg':svg,'color':color,'above':above})
        (out/f'raw-fill-{filled}-color-{"above" if above else "below"}.png').write_bytes(base64.b64decode(result))
    b.close()
