"""Optional Playwright regression for reference-based flat colors.

Run against an already-running Studio server; Playwright is test tooling only.
The synthetic case runs by default. Use --case real for the local portrait pair.
Fixtures, screenshots, downloads and a result summary are kept in --artifacts.
"""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import tempfile
import zipfile

from PIL import Image, ImageDraw
from playwright.sync_api import expect, sync_playwright


def make_synthetic(folder):
    sketch = Image.new('RGB', (100, 100), 'white')
    ink = ImageDraw.Draw(sketch)
    ink.rectangle((10, 10, 89, 89), outline='#ff00ff', width=3)
    ink.line((50, 12, 50, 87), fill='#ff00ff', width=3)
    reference = Image.new('RGB', sketch.size, 'white')
    color = ImageDraw.Draw(reference)
    color.rectangle((10, 10, 50, 89), fill='#e84e49', outline='black', width=3)
    color.rectangle((50, 10, 89, 89), fill='#2e80d1', outline='black', width=3)
    source, ref = folder / 'synthetic-sketch.png', folder / 'synthetic-reference.png'
    sketch.save(source)
    reference.save(ref)
    return source, ref


def snapshot(page):
    return page.evaluate('''async () => {
      const saved = await StudioEditor.serializeFlatColor();
      const record = saved.records[saved.current];
      return {current: saved.current, record, proposal: saved.proposals[record.state.proposalId] || null};
    }''')


def source_hash(page):
    return page.evaluate('''async () => {
      const file = await StudioEditor.processingSourceFile();
      return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', await file.arrayBuffer())),
        value => value.toString(16).padStart(2, '0')).join('');
    }''')


def image_hash(page, selector):
    return page.locator(selector).evaluate('''async image => {
      const bytes = await (await fetch(image.src)).arrayBuffer();
      return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)),
        value => value.toString(16).padStart(2, '0')).join('');
    }''')


def save_project(page, target):
    menu = page.locator('.editor-file-menu')
    if menu.get_attribute('open') is None:
        menu.locator('summary').click()
    with page.expect_download(timeout=120000) as saved:
        page.locator('#save-project').click()
    check_download(saved.value, target)
    return json.loads(target.read_text(encoding='utf-8'))


def open_project(page, target):
    page.reload(wait_until='networkidle')
    page.locator('#project-input').set_input_files(str(target))
    expect(page.locator('#status-label')).to_have_text('Proyecto abierto', timeout=60000)


def extended_checks(page, source, reference, project, applied_hash, original_hash, folder):
    page.locator('button[data-editor-mode="color"]').click()
    ensure_inspector(page)
    alternate = folder / 'alternate-reference.png'
    image = Image.open(reference).convert('RGB')
    image.putpixel((0, 0), (254, 254, 254))
    image.save(alternate)
    page.locator('[data-fc="reference-file"]').set_input_files(str(alternate))
    expect(page.locator('[data-fc="analyze"]')).to_be_enabled(timeout=30000)
    changed = snapshot(page)
    assert changed['proposal'] is None
    assert changed['record']['appliedId']
    assert source_hash(page) == applied_hash
    changed_path = folder / 'changed-reference.trazo'
    changed_project = save_project(page, changed_path)
    open_project(page, changed_path)
    assert snapshot(page)['record']['appliedId'] == changed['record']['appliedId']
    assert snapshot(page)['record']['state']['referenceHash'] == changed['record']['state']['referenceHash']
    assert snapshot(page)['proposal'] is None
    assert source_hash(page) == applied_hash

    # Invalid persistent assets must be rejected before the current session changes.
    corrupt = json.loads(json.dumps(changed_project))
    corrupt['flatColor']['assets'][changed['record']['appliedId']]['sha256'] = '0' * 64
    corrupt_path = folder / 'corrupt.trazo'
    corrupt_path.write_text(json.dumps(corrupt), encoding='utf-8')
    before = snapshot(page)['current']
    page.locator('#project-input').set_input_files(str(corrupt_path))
    expect(page.locator('#toast')).to_contain_text('dañada', timeout=60000)
    assert snapshot(page)['current'] == before
    assert source_hash(page) == applied_hash

    # A pre-feature project contains no flatColor block or snapshot references.
    legacy = json.loads(json.dumps(project))
    del legacy['flatColor']
    legacy['editor']['document'].pop('flatColorSnapshot', None)
    for version in legacy['editor']['versions']:
        version['document'].pop('flatColorSnapshot', None)
    legacy_path = folder / 'legacy.trazo'
    legacy_path.write_text(json.dumps(legacy), encoding='utf-8')
    open_project(page, legacy_path)
    assert source_hash(page) == original_hash
    assert snapshot(page)['record']['appliedId'] is None
    page.screenshot(path=str(folder / 'legacy-reopened.png'), full_page=True)


def barrier_checks(page, expected_source, folder):
    page.locator('button[data-editor-mode="color"]').click()
    ensure_inspector(page)
    if page.locator('[data-fc="open"]').get_attribute('aria-expanded') == 'false':
        page.locator('[data-fc="open"]').click()
    assert len(snapshot(page)['proposal']['regions']) == 2
    original_mask = image_hash(page, '#view-mask')
    page.locator('[data-fc="barrier"]').click()
    canvas = page.locator('.flat-color-layer canvas')
    box = canvas.bounding_box()
    page.mouse.move(box['x'] + box['width'] * .25, box['y'] + box['height'] * .12)
    page.mouse.down()
    page.mouse.move(box['x'] + box['width'] * .25, box['y'] + box['height'] * .87, steps=20)
    page.mouse.up()
    assert len(snapshot(page)['record']['state']['barriers']) == 1
    assert snapshot(page)['proposal'] is None
    assert image_hash(page, '#view-mask') == original_mask
    expect(page.locator('[data-fc="apply"]')).to_be_disabled()
    page.locator('#editor-undo').click()
    assert snapshot(page)['record']['state']['barriers'] == []
    assert len(snapshot(page)['proposal']['regions']) == 2
    page.locator('#editor-redo').click()
    assert len(snapshot(page)['record']['state']['barriers']) == 1
    assert snapshot(page)['proposal'] is None
    with page.expect_response(lambda response: '/api/flat-color/analyze' in response.url, timeout=120000) as analyzed:
        page.locator('[data-fc="analyze"]').click()
    assert analyzed.value.ok, analyzed.value.text()
    expect(page.locator('[data-fc="count"]')).to_contain_text('de 3 regiones')
    confirm_regions(page)
    assert source_hash(page) == expected_source
    assert image_hash(page, '#view-mask') == original_mask
    barrier_path = folder / 'barrier.trazo'
    save_project(page, barrier_path)
    open_project(page, barrier_path)
    assert len(snapshot(page)['record']['state']['barriers']) == 1
    assert len(snapshot(page)['proposal']['regions']) == 3
    assert source_hash(page) == expected_source
    page.locator('button[data-editor-mode="color"]').click()
    ensure_inspector(page)
    page.locator('[data-fc="open"]').click()
    page.screenshot(path=str(folder / 'barrier-reopened.png'), full_page=True)


def interaction_checks(page, expected_source):
    page.locator('button[data-editor-mode="color"]').click()
    ensure_inspector(page)
    if page.locator('[data-fc="open"]').get_attribute('aria-expanded') == 'false':
        page.locator('[data-fc="open"]').click()
    page.locator('.flat-color-region').first.focus()
    page.keyboard.press('Enter')
    expect(page.locator('[data-fc="selection"]')).to_be_visible()
    page.locator('[data-fc="manual"]').focus()
    page.keyboard.press('Tab')
    expect(page.locator('[data-fc="confirm"]')).to_be_focused()
    before = snapshot(page)['current']
    page.keyboard.press('Enter')
    assert snapshot(page)['current'] != before
    page.locator('[data-fc="view"]').focus()
    page.keyboard.press('Home')
    page.keyboard.press('ArrowDown')
    page.keyboard.press('Enter')
    expect(page.locator('[data-fc="view"]')).to_have_value('overlay')
    page.locator('[data-fc="view"]').select_option('proposal')
    board = page.locator('#artboard').bounding_box()
    page.locator('#zoom-in').click()
    assert page.locator('#artboard').bounding_box()['width'] > board['width']
    page.locator('[data-editor-tool="pan"]').click()
    canvas = page.locator('.flat-color-layer canvas').bounding_box()
    before = page.locator('#artboard').bounding_box()
    x, y = canvas['x'] + canvas['width'] * .2, canvas['y'] + canvas['height'] * .4
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + 18, y + 12, steps=6)
    page.mouse.up()
    after = page.locator('#artboard').bounding_box()
    assert abs(after['x'] - before['x'] - 18) < 1
    assert abs(after['y'] - before['y'] - 12) < 1
    page.locator('[data-editor-tool="select"]').click()
    page.locator('#zoom-fit').click()
    page.locator('[data-fc="close"]').focus()
    page.keyboard.press('Escape')
    expect(page.locator('.flat-color-reviewer')).to_be_hidden()
    expect(page.locator('[data-fc="open"]')).to_be_focused()
    page.keyboard.press('Enter')
    expect(page.locator('.flat-color-reviewer')).to_be_visible()
    assert source_hash(page) == expected_source


def capture_project(browser, project, url, folder, widths, themes):
    captures = []
    for width in widths:
        for theme in themes:
            page = browser.new_page(viewport={'width': width, 'height': 900})
            try:
                page.goto(url, wait_until='networkidle')
                page.locator(f'[data-theme-choice="{theme}"]').click()
                open_project(page, project)
                page.locator('button[data-editor-mode="color"]').click()
                ensure_inspector(page)
                if page.locator('.editor-zones-panel').is_visible():
                    page.locator('#editor-zones-toggle').click()
                page.wait_for_function("getComputedStyle(document.getElementById('toast')).opacity === '0'")
                page.evaluate('window.scrollTo(0, 0)')
                target = folder / f'real-{width}-{theme}.png'
                page.screenshot(path=str(target))
                captures.append({'width': width, 'height': 900, 'theme': theme,
                                 'source_sha256': source_hash(page), 'file': target.name,
                                 'browser': 'Chromium', 'browser_version': browser.version})
            finally:
                page.close()
    return captures


def original_view_hash(page):
    return page.locator('#view-original').evaluate('''async image => {
      const bytes = await (await fetch(image.src)).arrayBuffer();
      return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)),
        value => value.toString(16).padStart(2, '0')).join('');
    }''')


def ensure_inspector(page):
    panel = page.locator('.flat-color-workspace')
    if not panel.is_visible():
        page.locator('#right-panel-toggle').click()
    expect(panel).to_be_visible()


def confirm_regions(page):
    automatic = page.locator('[data-fc="confirm-auto"]')
    if automatic.is_enabled():
        automatic.click()
    state = snapshot(page)
    pending = [d for d in state['record']['state']['decisions'].values()
               if d['status'] not in ('confirmed', 'locked')]
    assignments = {a['region_id']: a for a in state['proposal']['assignments']}
    for decision in pending:
        name = re.compile(r'^' + re.escape(decision['region_id'][1:]) + r' · ')
        row = page.locator('.flat-color-region').filter(has_text=name)
        if not row.is_visible():
            tiny = page.locator('[data-fc="tiny"]')
            if tiny.get_attribute('open') is None:
                tiny.locator('summary').click()
        row.click()
        candidates = assignments[decision['region_id']].get('candidates', [])
        candidate = candidates[0] if candidates else None
        color = decision.get('color') or (candidate.get('color') if isinstance(candidate, dict)
                                          else candidate[0] if candidate else None)
        if color:
            page.locator('[data-fc="manual"]').fill(color)
            page.locator('[data-fc="confirm"]').click()
        else:
            page.locator('[data-fc="lock"]').click()
    expect(page.locator('[data-fc="count"]')).to_contain_text('0 de ')
    ensure_inspector(page)
    expect(page.locator('[data-fc="apply"]')).to_be_enabled()
    return len(pending)


def check_download(download, target):
    assert download.failure() is None
    download.save_as(target)
    assert target.stat().st_size > 0


def run_case(browser, source, reference, name, width, theme, folder, generate, extended, barriers, interactions):
    page = browser.new_page(viewport={'width': width, 'height': 900}, accept_downloads=True)
    page.add_init_script('''
      window.testJobForms = [];
      const originalFetch = window.fetch;
      window.fetch = async function(input, options) {
        if (String(input).endsWith('/api/jobs') && options?.body instanceof FormData) {
          const entry = {};
          for (const key of ['file', 'ink_source']) {
            const file = options.body.get(key);
            if (file instanceof Blob) {
              entry[key] = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', await file.arrayBuffer())),
                value => value.toString(16).padStart(2, '0')).join('');
            }
          }
          window.testJobForms.push(entry);
        }
        return originalFetch.apply(this, arguments);
      };
    ''')
    errors, requests, responses = [], [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('requestfailed', lambda request: requests.append({'url': request.url, 'error': request.failure}))
    page.on('dialog', lambda dialog: dialog.accept())
    label = f'{name}-{width}-{theme}'
    case_dir = folder / label
    case_dir.mkdir(parents=True, exist_ok=True)
    try:
        page.goto(run_case.url, wait_until='networkidle')
        page.locator(f'[data-theme-choice="{theme}"]').click()
        page.locator('#file-input').set_input_files(str(source))
        dimensions = Image.open(source).size
        expect(page.locator('#canvas-dimensions')).to_contain_text(str(dimensions[0]), timeout=30000)
        expect(page.locator('.flat-color-workspace')).to_be_hidden()
        expect(page.locator('.flat-color-reviewer')).to_be_hidden()
        if generate:
            if not page.locator('#ink-mode').is_visible():
                page.locator('#right-panel-toggle').click()
            page.locator('#ink-mode').select_option('magenta')
            page.locator('#generate').click()
            expect(page.locator('#status-label')).to_have_text('Capas generadas', timeout=120000)
            baseline_mask = image_hash(page, '#view-mask')
            page.locator('#editor-versions').click()
            page.locator('#editor-save-version').click()
            page.locator('#editor-versions-dialog').get_by_role('button', name='Cerrar', exact=True).click()
        page.locator('button[data-editor-mode="color"]').click()
        ensure_inspector(page)
        expect(page.locator('[data-fc="apply"]')).to_be_disabled()
        page.locator('[data-fc="reference-file"]').set_input_files(str(reference))
        expect(page.locator('[data-fc="analyze"]')).to_be_enabled(timeout=30000)
        with page.expect_response(lambda response: '/api/flat-color/analyze' in response.url,
                                  timeout=120000) as analyzed:
            page.locator('[data-fc="analyze"]').click()
        response = analyzed.value
        responses.append({'kind': 'analyze', 'status': response.status})
        assert response.ok, response.text()
        expect(page.locator('[data-fc="count"]')).to_contain_text('regiones por revisar', timeout=30000)
        proposal = snapshot(page)['proposal']
        assert proposal and len(proposal['regions']) >= 2
        assert page.locator('.flat-color-reviewer').is_visible()
        for view in ('sketch', 'reference', 'overlay', 'proposal'):
            page.locator('[data-fc="view"]').select_option(view)
        manual_count = confirm_regions(page)
        page.screenshot(path=str(case_dir / 'review.png'), full_page=True)
        with page.expect_download(timeout=120000) as exported:
            page.locator('[data-fc="export"]').click()
        archive_path = case_dir / 'flat-colors.zip'
        check_download(exported.value, archive_path)
        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
            assert any(n.endswith('.png') for n in names)
            assert any(n.endswith('.json') for n in names)
        original_hash = hashlib.sha256(source.read_bytes()).hexdigest()
        assert source_hash(page) == original_hash
        assert original_view_hash(page) == original_hash
        with page.expect_response(lambda response: '/api/flat-color/render' in response.url,
                                  timeout=120000) as rendered:
            page.locator('[data-fc="apply"]').click()
        response = rendered.value
        responses.append({'kind': 'render', 'status': response.status})
        assert response.ok, response.text()
        result = response.json()
        assert result['report']['protected_pixels_changed'] == 0
        assert result['report']['outside_allowed_pixels_changed'] == 0
        expect(page.locator('#editor-pending')).to_contain_text('Color aplicado', timeout=30000)
        applied = snapshot(page)
        assert applied['record']['appliedId']
        applied_hash = source_hash(page)
        assert applied_hash != original_hash
        assert original_view_hash(page) == original_hash
        expect(page.locator('#editor-export-svg')).to_be_disabled()
        composite = Image.open(io.BytesIO(base64.b64decode(result['composite_png']))).convert('RGB')
        original = Image.open(source).convert('RGB')
        assert composite.size == original.size
        before, after = original.tobytes(), composite.tobytes()
        for i in range(0, len(before), 3):
            if before[i:i + 3] == b'\xff\x00\xff':
                assert after[i:i + 3] == before[i:i + 3], 'Original magenta ink was changed'
        if name == 'synthetic':
            assert composite.getpixel((25, 50)) == (232, 78, 73)
            assert composite.getpixel((70, 50)) == (46, 128, 209)
            assert composite.getpixel((0, 0)) == (255, 255, 255)
        page.locator('#editor-undo').click()
        assert snapshot(page)['record']['appliedId'] is None
        assert source_hash(page) == original_hash
        page.locator('#editor-redo').click()
        assert snapshot(page)['record']['appliedId'] == applied['record']['appliedId']
        assert source_hash(page) == applied_hash
        assert original_view_hash(page) == original_hash
        page.screenshot(path=str(case_dir / 'applied.png'), full_page=True)
        file_menu = page.locator('.editor-file-menu')
        if file_menu.get_attribute('open') is None:
            file_menu.locator('summary').click()
        with page.expect_download(timeout=120000) as saved:
            page.locator('#save-project').click()
        project_path = case_dir / 'project.trazo'
        check_download(saved.value, project_path)
        project = json.loads(project_path.read_text(encoding='utf-8'))
        assert base64.b64decode(project['source']['data']) == source.read_bytes()
        saved_record = project['flatColor']['records'][project['flatColor']['current']]
        assert saved_record['appliedId'] == applied['record']['appliedId']
        page.reload(wait_until='networkidle')
        page.locator('#project-input').set_input_files(str(project_path))
        expect(page.locator('#status-label')).to_have_text('Proyecto abierto', timeout=60000)
        assert snapshot(page)['record']['appliedId'] == applied['record']['appliedId']
        assert source_hash(page) == applied_hash
        expect(page.locator('#editor-pending')).to_contain_text('Color aplicado')
        assert len(snapshot(page)['proposal']['regions']) == len(proposal['regions'])
        page.locator('button[data-editor-mode="color"]').click()
        ensure_inspector(page)
        page.locator('[data-fc="open"]').click()
        expect(page.locator('[data-fc="count"]')).to_contain_text('0 de ')
        page.screenshot(path=str(case_dir / 'reopened.png'), full_page=True)
        if generate:
            page.locator('[data-fc="close"]').click()
            with page.expect_request(lambda request: request.method == 'POST' and request.url.endswith('/api/jobs'), timeout=120000) as generated:
                page.locator('#generate').click()
            form = page.evaluate('window.testJobForms.at(-1)')
            assert form['ink_source'] == original_hash
            assert form['file'] == applied_hash
            expect(page.locator('#status-label')).to_have_text('Capas generadas', timeout=120000)
            expect(page.locator('#editor-pending')).not_to_contain_text('Color aplicado')
            assert source_hash(page) == applied_hash
            assert image_hash(page, '#view-mask') == baseline_mask
            page.locator('#editor-versions').click()
            page.locator('.editor-version').last.click()
            assert source_hash(page) == original_hash
            page.locator('#editor-versions').click()
            page.locator('.editor-version').first.click()
            assert source_hash(page) == applied_hash
            expect(page.locator('#editor-pending')).not_to_contain_text('Color aplicado')
            export_menu = page.locator('.editor-export-menu')
            if export_menu.get_attribute('open') is None:
                export_menu.locator('summary').click()
            with page.expect_download(timeout=120000) as exported:
                page.locator('#download-all').click()
            pipeline_path = case_dir / 'generated-original-layers.zip'
            check_download(exported.value, pipeline_path)
            with zipfile.ZipFile(pipeline_path) as archive:
                color_name = next(n for n in archive.namelist() if n.endswith('-color.png'))
                ink_name = next(n for n in archive.namelist() if n.endswith('-trazos.svg'))
                assert archive.read(ink_name).startswith(b'<?xml') or b'<svg' in archive.read(ink_name)
                color = Image.open(io.BytesIO(archive.read(color_name))).convert('RGBA')
                assert color.size == original.size
                rgba = color.tobytes()
                assert all(rgba[i:i + 4] != b'\xff\x00\xff\xff' for i in range(0, len(rgba), 4)), 'Magenta ink leaked into generated color'
                if name == 'synthetic':
                    assert color.getpixel((25, 50)) == (232, 78, 73, 255)
                    assert color.getpixel((70, 50)) == (46, 128, 209, 255)
            if export_menu.get_attribute('open') is not None:
                export_menu.locator('summary').click()
            if page.locator('.editor-zones-panel').is_visible():
                page.locator('#editor-zones-toggle').click()
            save_project(page, case_dir / 'generated.trazo')
            page.screenshot(path=str(case_dir / 'generated.png'), full_page=True)
        if interactions:
            interaction_checks(page, applied_hash)
        if barriers:
            assert name == 'synthetic', '--barriers requires the synthetic fixture'
            barrier_checks(page, applied_hash, case_dir)
        if extended:
            extended_checks(page, source, reference, project, applied_hash, original_hash, case_dir)
        assert not errors, errors
        return {'case': label, 'passed': True, 'regions': len(proposal['regions']),
                'manual_reviews': manual_count, 'responses': responses, 'request_failures': requests,
                'page_errors': errors, 'generated': generate, 'extended': extended, 'barriers': barriers,
                'interactions': interactions}
    except Exception:
        page.screenshot(path=str(case_dir / 'failure.png'), full_page=True)
        (case_dir / 'failure.html').write_text(page.content(), encoding='utf-8')
        (case_dir / 'failure.json').write_text(json.dumps({'page_errors': errors, 'requests': requests,
                                                        'responses': responses}, indent=2), encoding='utf-8')
        raise
    finally:
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8766')
    parser.add_argument('--browser-executable')
    parser.add_argument('--artifacts', type=Path)
    parser.add_argument('--case', choices=('synthetic', 'real'), action='append')
    parser.add_argument('--width', type=int, action='append')
    parser.add_argument('--theme', choices=('light', 'dark'), action='append')
    parser.add_argument('--generate', action='store_true', help='Also generate layers before and after applying color')
    parser.add_argument('--extended', action='store_true', help='Also check changed references, corrupt assets and pre-feature projects')
    parser.add_argument('--barriers', action='store_true', help='Also draw, undo, redo, analyze and reopen a synthetic barrier')
    parser.add_argument('--interactions', action='store_true', help='Also test keyboard confirmation, Escape, zoom and pan')
    parser.add_argument('--capture-project', type=Path, help='Capture a previously generated project without rerunning the flow')
    args = parser.parse_args()
    folder = args.artifacts or Path(tempfile.mkdtemp(prefix='trazo-flat-color-browser-'))
    folder.mkdir(parents=True, exist_ok=True)
    pairs = {} if args.capture_project else {'synthetic': make_synthetic(folder)}
    root = Path(__file__).resolve().parents[2]
    pairs['real'] = (root / 'experiments/boceto-a-color/boceto.png',
                     root / 'experiments/boceto-a-color/boceto-color.png')
    run_case.url = args.url
    results = []
    print(json.dumps({'artifacts': str(folder)}), flush=True)
    with sync_playwright() as p:
        launch = {'headless': True}
        if args.browser_executable:
            launch['executable_path'] = args.browser_executable
        browser = p.chromium.launch(**launch)
        try:
            if args.capture_project:
                captures = capture_project(browser, args.capture_project, args.url, folder,
                                           args.width or (1280, 400), args.theme or ('dark',))
                (folder / 'captures.json').write_text(json.dumps(captures, indent=2), encoding='utf-8')
                print(json.dumps({'captures': captures}), flush=True)
                return
            for name in args.case or ('synthetic',):
                for width in args.width or (1280, 390):
                    for theme in args.theme or ('light', 'dark'):
                        print(json.dumps({'running': f'{name}-{width}-{theme}'}), flush=True)
                        result = run_case(browser, *pairs[name], name, width, theme, folder, args.generate, args.extended, args.barriers, args.interactions)
                        results.append(result)
                        (folder / 'results.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
                        print(json.dumps(result), flush=True)
        finally:
            browser.close()


if __name__ == '__main__':
    main()
