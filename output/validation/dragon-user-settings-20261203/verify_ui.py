from pathlib import Path
import json
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent
with sync_playwright() as p:
    b=p.chromium.launch(headless=True);page=b.new_page(viewport={'width':1800,'height':1150},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8765')
    source=out.parents[2]/'outputs/dragon-avanzado/dragon-plano-celshading.png'
    page.locator('#file-input').set_input_files(str(source));page.wait_for_function('state.width===1774 && state.file')
    page.locator('#ink-mode').select_option('magenta')
    page.locator('[data-editor-mode="color"]').click()
    page.locator('#color-fill-under-ink').check()
    page.locator('#generate').click()
    page.wait_for_function('state.result && !document.querySelector("#processing-dialog").open',timeout=120000)
    page.locator('[data-editor-mode="color"]').click()
    page.locator('#color-groups-inset').select_option('0')
    evidence=page.evaluate('''() => ({
      referenceBlockVisible:!!document.querySelector('#flat-color-title').closest('section').getClientRects().length,
      moduleRetained:typeof FlatColorWorkspace.mount==='function',
      margin:document.querySelector('#color-groups-inset').value,
      fill:document.querySelector('#color-fill-under-ink').checked,
      groupsAnalyzed:!!colorGroups,paths:state.result.paths,
      marginVisible:!!document.querySelector('#color-groups-inset').getClientRects().length
    })''')
    page.screenshot(path=str(out/'panel-color-simplificado-ui.png'))
    page.locator('.editor-export-menu summary').click()
    with page.expect_download() as download:page.locator('#download-all').click()
    download.value.save_as(out/'capas-originales-relleno.zip')
    evidence['originalExportDownloaded']=True
    evidence['pageErrors']=errors
    (out/'ui-after-change.json').write_text(json.dumps(evidence,indent=2))
    print(json.dumps(evidence,indent=2));b.close()
