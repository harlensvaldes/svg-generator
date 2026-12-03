"""Exercise the user's settings through the actual UI. No product modifications."""
from pathlib import Path
import json,base64,hashlib
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
SOURCE=ROOT/'outputs/dragon-avanzado/dragon-plano-celshading.png'
OUT.mkdir(parents=True,exist_ok=True)
records=[]; errors=[]; requests=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for filled in [False,True]:
        context=browser.new_context(viewport={'width':1800,'height':1150},accept_downloads=True)
        page=context.new_page();page.set_default_timeout(30000)
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('request',lambda r: requests.append({'url':r.url,'body':r.post_data}) if '/api/color-groups' in r.url else None)
        page.goto('http://127.0.0.1:8765')
        page.locator('#file-input').set_input_files(str(SOURCE))
        page.wait_for_function('state.file && state.width===1774')
        page.locator('#ink-mode').select_option('magenta')
        page.locator('#editor-generation summary').click()
        page.locator('#settings-tab-color').click()
        page.locator('#color-fill-under-ink').set_checked(filled)
        page.locator('#editor-generation summary').click()
        page.locator('#generate').click()
        page.wait_for_function('state.result && !document.querySelector("#processing-dialog").open',timeout=120000)
        result=page.evaluate('state.result')
        prefix=f'fill-{int(filled)}'
        (OUT/f'{prefix}-generation.json').write_text(json.dumps({k:v for k,v in result.items() if k not in ['files','zip','mask_preview_png','color_preview_png','color_export_png']},indent=2),encoding='utf-8')
        for name,obj in result['files'].items():
            (OUT/f'{prefix}-raw-{name}').write_bytes(base64.b64decode(obj['data']))
        page.locator('[data-editor-mode="color"]').click()
        # Entering Color does not always auto-analyze; trigger its real control.
        if page.locator('#analyze-color-groups').is_visible():page.locator('#analyze-color-groups').click()
        page.wait_for_function('colorGroups && !colorGroupsBusy',timeout=120000)
        for margin in [2,0]:
            page.locator('#color-groups-inset').select_option(str(margin))
            page.wait_for_function(f'colorGroups && colorGroups.inset==={margin} && !colorGroupsBusy',timeout=120000)
            svg=page.evaluate('editedColorSvg()')
            (OUT/f'{prefix}-margin-{margin}-color.svg').write_text(svg,encoding='utf-8')
            for above in [True,False]:
                page.locator('#color-groups-above').set_checked(above)
                tag=f'{prefix}-margin-{margin}-color-{ "above" if above else "below"}'
                page.screenshot(path=str(OUT/f'{tag}-ui.png'))
                record=page.evaluate('''() => ({
                  fill:document.querySelector('#color-fill-under-ink').checked,
                  margin:colorGroups.inset,above:document.querySelector('#color-groups-above').checked,
                  paths:state.result.paths,groups:document.querySelector('#color-groups-stats').textContent,
                  layers:['view-color','view-color-groups','view-strokes','editor-stroke-canvas'].map(id=>{
                    const e=document.getElementById(id),s=getComputedStyle(e);return {id,display:s.display,visibility:s.visibility,z:s.zIndex,classes:e.className?.baseVal??e.className};}),
                  enabled:state.enabled,width:state.width,height:state.height
                })''')
                record['tag']=tag;record['svg_sha256']=hashlib.sha256(svg.encode()).hexdigest()
                records.append(record)
                png=page.evaluate('''async (above) => {
                  const get=async(s)=>{const i=new Image();i.src=URL.createObjectURL(new Blob([s],{type:'image/svg+xml'}));await i.decode();return i};
                  const [ink,color]=await Promise.all([get(StudioEditor.svg()),get(editedColorSvg())]);
                  const c=document.createElement('canvas');c.width=state.width;c.height=state.height;const x=c.getContext('2d');
                  for(const i of (above?[ink,color]:[color,ink])) x.drawImage(i,0,0);
                  return c.toDataURL('image/png').split(',')[1];
                }''',above)
                (OUT/f'{tag}-composite.png').write_bytes(base64.b64decode(png))
                print(tag,record['paths'],record['groups'],flush=True)
            if margin==0:
                page.locator('details.editor-color-downloads summary').click()
                with page.expect_download() as dl:page.locator('#download-edited-zip').click()
                dl.value.save_as(OUT/f'{prefix}-margin-0-edited.zip')
                page.locator('details.editor-color-downloads summary').click()
        context.close()
    browser.close()
(OUT/'ui-records.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
(OUT/'errors.json').write_text(json.dumps(errors,indent=2))
# Keep field names/values, not multipart image bytes.
(OUT/'color-request-fields.json').write_text(json.dumps([{'url':r['url'],'has_fill_under_ink':'name="fill_under_ink"' in (r['body'] or ''),'has_simplified_only':'name="simplified_only"' in (r['body'] or '')} for r in requests],indent=2))
