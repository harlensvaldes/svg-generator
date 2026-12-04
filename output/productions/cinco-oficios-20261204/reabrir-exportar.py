"""Invoke existing Studio UI; preserve its emitted download bytes unchanged."""
import base64
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
START = time.monotonic()
events = []


def note(stage, elapsed, **details):
    events.append(dict(stage=stage, seconds=elapsed,
                       utc=datetime.now(timezone.utc).isoformat(), **details))
    (OUT / 'export-log.json').write_text(json.dumps(events, indent=2), encoding='utf-8')


def install_download_observer(page):
    page.evaluate('''() => {
      window.emittedDownload = null;
      document.addEventListener('click', e => {
        const a = e.target.closest('a[download]');
        if (a?.href.startsWith('blob:')) {
          window.emittedDownload = {name:a.download,
            promise:fetch(a.href).then(r=>r.blob()).then(blob=>new Promise(resolve=>{
              const reader=new FileReader();
              reader.onload=()=>resolve({size:blob.size,data:reader.result});
              reader.readAsDataURL(blob);
            }))};
        }
      }, {capture:true});
    }''')


def emitted_file(page, selector, filename, timeout=60000):
    started = time.monotonic()
    page.evaluate('window.emittedDownload=null')
    page.locator(selector).evaluate('(e)=>e.click()')
    page.wait_for_function('window.emittedDownload!==null', timeout=timeout)
    payload = page.evaluate('async()=>({name:emittedDownload.name,...await emittedDownload.promise})')
    data = base64.b64decode(payload['data'].split(',', 1)[1])
    assert len(data) == payload['size'] and len(data) > 0
    (OUT / filename).write_bytes(data)
    note(filename, time.monotonic()-started, bytes=len(data), emittedName=payload['name'])


with sync_playwright() as pw:
    browser = pw.chromium.connect_over_cdp('http://127.0.0.1:9334')
    page = browser.contexts[0].new_page()
    page.goto('http://127.0.0.1:8765')
    install_download_observer(page)
    started = time.monotonic()
    page.locator('#project-input').set_input_files(str(OUT / 'organizado.trazo'))
    page.wait_for_function('''state.result && !state.restoring &&
      document.querySelector('#status-label').textContent==='Proyecto abierto' &&
      StudioEditor.hasStrokes()''', timeout=60000)
    current = page.evaluate('StudioEditor.organization.getDocument()')
    (OUT / 'reopened-live.json').write_text(json.dumps(current), encoding='utf-8')
    page.screenshot(path=str(OUT / 'reapertura.png'))
    emitted_file(page, '#save-project', 'reabierto.trazo')
    note('real-ui-reopen', time.monotonic()-started, status=current['status'],
         expected=current['expected'])
    emitted_file(page, '#editor-export-svg', 'trazos.svg')
    emitted_file(page, '#editor-export-zip', 'capas-editadas.zip')
    page.locator('#editor-export-animation').evaluate('(e)=>e.click()')
    available = page.locator('#animation-format option[value=mp4]').is_disabled() is False
    chosen = 'mp4' if available else 'gif'
    page.locator('#animation-format').select_option(chosen)
    page.locator('#animation-duration').select_option('20')
    page.locator('#animation-resolution').select_option('640')
    page.locator('#animation-export-hand').check()
    emitted_file(page, '#animation-export-start', 'video-completo.'+chosen, timeout=90000)
    note('all-ui-exports', time.monotonic()-START, mp4Available=available,
         videoFormat=chosen, requestedSeconds=20, requestedMaxSide=640,
         requestedCaptureFps=30 if available else 10)
    print(json.dumps(events, indent=2), flush=True)
