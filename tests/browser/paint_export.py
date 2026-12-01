"""Exercise the layered paint download in a real browser."""
import io
import argparse
from pathlib import Path
import tempfile
import zipfile
from xml.etree import ElementTree as ET
from PIL import Image
from playwright.sync_api import sync_playwright, expect
from flat_color import ensure_inspector, open_project, snapshot

ROOT=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--url',default='http://127.0.0.1:8767')
parser.add_argument('--browser-executable')
parser.add_argument('--project',type=Path,help='Open an existing project with a reviewed but unapplied proposal. Test decisions are made in memory only.')
args=parser.parse_args()
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path=args.browser_executable)
    page=browser.new_page()
    page.on('pageerror',lambda e: print('ERROR',e))
    page.on('response',lambda r: print('RESPONSE',r.status) if '/api/paint-reveal' in r.url else None)
    page.goto(args.url,wait_until='networkidle')
    if args.project:
        open_project(page,args.project)
        page.locator('button[data-editor-mode="color"]').click()
        ensure_inspector(page)
        saved=snapshot(page)
        assert saved['record']['appliedId'] is None
        expect(page.locator('#download-paint-package')).to_be_disabled()
        expect(page.locator('#paint-export-status')).to_contain_text('La propuesta está lista para aplicarse')
        print('UNAPPLIED_BLOCKED',flush=True)
        page.locator('[data-fc="open"]').click()
    else:
        page.locator('#file-input').set_input_files(str(ROOT/'experiments/boceto-a-color/boceto.png'))
        expect(page.locator('#canvas-dimensions')).to_contain_text('1254')
        page.locator('#ink-mode').select_option('magenta')
        page.locator('#generate').click()
        expect(page.locator('#status-label')).to_have_text('Capas generadas',timeout=120000)
        page.locator('button[data-editor-mode="color"]').click()
        ensure_inspector(page)
        page.locator('[data-fc="reference-file"]').set_input_files(str(ROOT/'experiments/boceto-a-color/boceto-color.png'))
        expect(page.locator('[data-fc="analyze"]')).to_be_enabled()
        with page.expect_response(lambda response: '/api/flat-color/analyze' in response.url) as analyzed, \
             page.expect_response(lambda response: '/api/flat-color/render' in response.url) as rendered:
            page.locator('[data-fc="analyze"]').click()
        assert analyzed.value.ok
        assert rendered.value.ok
        expect(page.locator('[data-fc="count"]')).to_contain_text('regiones con señales de baja confianza')
        expect(page.locator('#download-paint-package')).to_be_disabled()
    if args.project:
        with page.expect_response(lambda response: '/api/flat-color/render' in response.url) as rendered:
            page.locator('[data-fc="apply"]').click()
        assert rendered.value.ok
    expect(page.locator('#editor-pending')).to_contain_text('Color aplicado',timeout=60000)
    expect(page.locator('#download-paint-package')).to_be_disabled()
    page.locator('[data-fc="close"]').click()
    page.locator('#generate').click()
    expect(page.locator('#status-label')).to_have_text('Capas generadas',timeout=120000)
    page.locator('button[data-editor-mode="color"]').click()
    page.locator('.editor-color-downloads > summary').click()
    expect(page.locator('#download-paint-package')).to_be_enabled()
    try:
        with page.expect_download(timeout=15000) as downloaded:
            page.locator('#download-paint-package').click()
        print('DOWNLOADED',downloaded.value.suggested_filename)
        with tempfile.TemporaryDirectory() as folder:
            target=Path(folder)/'paint.zip'
            downloaded.value.save_as(target)
            with zipfile.ZipFile(target) as archive:
                assert len(archive.namelist())==2
                for name in archive.namelist():
                    svg=archive.read(name).decode('utf-8')
                    root=ET.fromstring(svg)
                    picture=root.find('{http://www.w3.org/2000/svg}image')
                    assert picture is not None
                    import base64
                    pixels=Image.open(io.BytesIO(base64.b64decode(picture.get('{http://www.w3.org/1999/xlink}href').split(',')[1]))).convert('RGBA')
                    assert pixels.getchannel('A').getbbox() is not None
                    is_color=name.endswith('-color-guiado.svg')
                    if is_color:
                        colorful=sum(a>127 and max(r,g,b)-min(r,g,b)>20 for r,g,b,a in pixels.getdata())
                        assert colorful>1000, (name,colorful)
                        print('COLORED_PIXELS',colorful,flush=True)
                    visible=page.evaluate('''async svg=>{
                      const url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}));
                      try {const img=new Image();await new Promise((ok,fail)=>{img.onload=ok;img.onerror=fail;img.src=url;});
                        const canvas=document.createElement('canvas');canvas.width=img.width;canvas.height=img.height;
                        const ctx=canvas.getContext('2d');ctx.drawImage(img,0,0);
                        const data=ctx.getImageData(0,0,img.width,img.height).data;
                        let alpha=0,color=0;for(let i=0;i<data.length;i+=4){if(data[i+3]>127){alpha++;if(Math.max(...data.slice(i,i+3))-Math.min(...data.slice(i,i+3))>20)color++;}}
                        return {alpha,color};
                      }finally{URL.revokeObjectURL(url);}
                    }''',svg)
                    assert visible['alpha']>0, name
                    if is_color: assert visible['color']>1000, (name,visible)
                    print('VISIBLE',name)
    except Exception:
        print('STATUS',page.locator('#paint-export-status').inner_text())
        print('TOAST',page.locator('#toast').inner_text())
        raise
    finally:
        browser.close()
