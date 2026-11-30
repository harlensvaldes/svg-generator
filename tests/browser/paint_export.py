"""Exercise the layered paint download in a real browser."""
import io
import argparse
from pathlib import Path
import tempfile
import zipfile
from xml.etree import ElementTree as ET
from PIL import Image
from playwright.sync_api import sync_playwright, expect
from flat_color import confirm_regions

ROOT=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--url',default='http://127.0.0.1:8767')
parser.add_argument('--browser-executable')
args=parser.parse_args()
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path=args.browser_executable)
    page=browser.new_page()
    page.on('pageerror',lambda e: print('ERROR',e))
    page.on('response',lambda r: print('RESPONSE',r.status) if '/api/paint-reveal' in r.url else None)
    page.goto(args.url,wait_until='networkidle')
    page.locator('#file-input').set_input_files(str(ROOT/'experiments/boceto-a-color/boceto.png'))
    expect(page.locator('#canvas-dimensions')).to_contain_text('1254')
    page.locator('#ink-mode').select_option('magenta')
    page.locator('#generate').click()
    expect(page.locator('#status-label')).to_have_text('Capas generadas',timeout=120000)
    page.locator('button[data-editor-mode="color"]').click()
    page.locator('[data-fc="reference-file"]').set_input_files(str(ROOT/'experiments/boceto-a-color/boceto-color.png'))
    expect(page.locator('[data-fc="analyze"]')).to_be_enabled()
    page.locator('[data-fc="analyze"]').click()
    expect(page.locator('[data-fc="count"]')).to_contain_text('regiones por revisar')
    confirm_regions(page)
    page.locator('[data-fc="apply"]').click()
    expect(page.locator('#editor-pending')).to_contain_text('Color aplicado')
    page.locator('[data-fc="close"]').click()
    page.locator('#generate').click()
    expect(page.locator('#status-label')).to_have_text('Capas generadas',timeout=120000)
    page.locator('button[data-editor-mode="color"]').click()
    page.locator('.editor-color-downloads > summary').click()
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
                    pixels=Image.open(io.BytesIO(base64.b64decode(picture.get('{http://www.w3.org/1999/xlink}href').split(',')[1])))
                    assert pixels.getchannel('A').getbbox() is not None
                    visible=page.evaluate('''async svg=>{
                      const url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}));
                      try {const img=new Image();await new Promise((ok,fail)=>{img.onload=ok;img.onerror=fail;img.src=url;});
                        const canvas=document.createElement('canvas');canvas.width=img.width;canvas.height=img.height;
                        const ctx=canvas.getContext('2d');ctx.drawImage(img,0,0);
                        return ctx.getImageData(0,0,img.width,img.height).data.some((v,i)=>i%4===3&&v>0);
                      }finally{URL.revokeObjectURL(url);}
                    }''',svg)
                    assert visible, name
                    print('VISIBLE',name)
    except Exception:
        print('STATUS',page.locator('#paint-export-status').inner_text())
        print('TOAST',page.locator('#toast').inner_text())
        raise
    finally:
        browser.close()
