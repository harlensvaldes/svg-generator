"""Independent Chromium SVG rasterization, no product code changes."""
from pathlib import Path
import base64, json
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    page=b.new_page()
    for path in out.glob('*.svg'):
        uri='data:image/svg+xml;base64,'+base64.b64encode(path.read_bytes()).decode()
        png=page.evaluate('''async (uri) => {
          const im = new Image(); im.src=uri; await im.decode();
          const c=document.createElement('canvas'); c.width=im.naturalWidth; c.height=im.naturalHeight;
          c.getContext('2d').drawImage(im,0,0);
          return c.toDataURL('image/png').split(',')[1];
        }''',uri)
        path.with_suffix('.png').write_bytes(base64.b64decode(png))
    (out/'renderer.json').write_text(json.dumps({'engine':'Chromium','version':b.version}),encoding='utf-8')
    b.close()
