"""Optional browser regression for selecting one disconnected color region."""
import argparse
import base64
import io
from pathlib import Path
import tempfile
import zipfile
from xml.etree import ElementTree

from PIL import Image, ImageDraw
from playwright.sync_api import expect, sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8765')
    parser.add_argument('--browser-executable')
    parser.add_argument('--screenshot', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
        image = Image.new('RGB', (240, 160), 'white')
        draw = ImageDraw.Draw(image)
        draw.rectangle((20, 20, 100, 140), fill='#ee8800', outline='black', width=5)
        draw.rectangle((140, 20, 220, 140), fill='#ee8800', outline='black', width=5)
        draw.rectangle((110, 22, 130, 55), fill='#ee8800', outline='black', width=2)
        draw.rectangle((50, 50, 70, 80), fill='white', outline='black', width=3)
        source = Path(folder) / 'regions.png'
        image.save(source)
        launch = {'headless': True}
        if args.browser_executable:
            launch['executable_path'] = args.browser_executable
        browser = p.chromium.launch(**launch)
        try:
            page = browser.new_page(viewport={'width': 1440, 'height': 900}, accept_downloads=True)
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(args.url, wait_until='networkidle')
            page.locator('#file-input').set_input_files(str(source))
            expect(page.locator('#canvas-dimensions')).to_contain_text('240', timeout=30000)
            page.locator('#generate').click()
            page.get_by_text('Capas generadas', exact=True).wait_for(timeout=90000)
            page.locator('#toggle-color-editor').click()
            expect(page.locator('#region-selection-toggle')).to_be_disabled()
            page.locator('#analyze-color-groups').click()
            page.locator('#color-groups-results').wait_for(state='visible', timeout=90000)

            # The tool is opt-in and Shift adds/removes individual regions.
            board = page.locator('#artboard').bounding_box()
            page.mouse.click(board['x'] + board['width'] * 35 / 240,
                             board['y'] + board['height'] * 110 / 160)
            expect(page.locator('#selected-color-region')).to_be_hidden()
            toggle = page.locator('#region-selection-toggle')
            toggle.focus()
            page.keyboard.press('Space')
            expect(toggle).to_have_attribute('aria-pressed', 'true')
            page.mouse.click(board['x'] + board['width'] * 35 / 240,
                             board['y'] + board['height'] * 110 / 160)
            page.keyboard.down('Shift')
            page.mouse.click(board['x'] + board['width'] * 165 / 240,
                             board['y'] + board['height'] * 110 / 160)
            page.keyboard.up('Shift')
            expect(page.locator('#region-selection-count')).to_have_text('2 zonas seleccionadas')
            page.keyboard.down('Shift')
            page.mouse.click(board['x'] + board['width'] * 165 / 240,
                             board['y'] + board['height'] * 110 / 160)
            page.keyboard.up('Shift')
            expect(page.locator('#region-selection-count')).to_have_text('1 zona seleccionada')
            page.keyboard.down('Shift')
            page.mouse.click(board['x'] + board['width'] * 165 / 240,
                             board['y'] + board['height'] * 110 / 160)
            page.keyboard.up('Shift')
            page.locator('#region-color').fill('#a436ed')
            page.locator('#settings-tab-color').click()
            with page.expect_download(timeout=90000) as downloaded:
                page.locator('#download-edited-png').click()
            multi = Path(folder) / 'multi.png'
            downloaded.value.save_as(multi)
            with Image.open(multi).convert('RGBA') as color:
                assert color.getpixel((35, 110)) == (164, 54, 237, 255)
                assert color.getpixel((165, 110)) == (164, 54, 237, 255)
                assert color.getpixel((120, 40))[:3] != (164, 54, 237)
                assert color.getpixel((60, 65))[:3] != (164, 54, 237)
            with page.expect_download(timeout=90000) as downloaded:
                page.locator('#download-edited-svg').click()
            multi_svg = Path(folder) / 'multi.svg'
            downloaded.value.save_as(multi_svg)
            svg_text = multi_svg.read_text(encoding='utf-8')
            assert svg_text.count('#a436ed') == 2 and '#b149ed' not in svg_text
            with page.expect_download(timeout=90000) as downloaded:
                page.locator('#download-paint-package').click()
            multi_paint = Path(folder) / 'multi-paint.zip'
            downloaded.value.save_as(multi_paint)
            with zipfile.ZipFile(multi_paint) as archive:
                name = next(n for n in archive.namelist() if n.endswith('-color-guiado.svg'))
                root = ElementTree.fromstring(archive.read(name))
                href = root.find('{http://www.w3.org/2000/svg}image').get('{http://www.w3.org/1999/xlink}href')
                with Image.open(io.BytesIO(base64.b64decode(href.split(',', 1)[1]))).convert('RGBA') as guided:
                    assert guided.getpixel((35, 110)) == (164, 54, 237, 255)
                    assert guided.getpixel((165, 110)) == (164, 54, 237, 255)
                    assert guided.getpixel((120, 40))[:3] != (164, 54, 237)
            toggle.click()
            expect(toggle).to_have_attribute('aria-pressed', 'false')
            expect(page.locator('#selected-color-region')).to_be_hidden()
            toggle.click()
            board = page.locator('#artboard').bounding_box()
            page.mouse.click(board['x'] + board['width'] * 35 / 240,
                             board['y'] + board['height'] * 110 / 160)
            page.keyboard.down('Shift')
            page.mouse.click(board['x'] + board['width'] * 165 / 240,
                             board['y'] + board['height'] * 110 / 160)
            page.keyboard.up('Shift')
            page.locator('#reset-color-region').click()

            # The left and right rectangles share a palette group; change only the left.
            board = page.locator('#artboard').bounding_box()
            page.mouse.click(board['x'] + board['width'] * 35 / 240,
                             board['y'] + board['height'] * 110 / 160)
            expect(page.locator('#selected-color-region')).to_be_visible()
            page.locator('#region-color').fill('#1388ee')
            if args.screenshot:
                page.screenshot(path=str(args.screenshot))
            page.locator('#color-groups-inset').select_option('3')
            expect(page.locator('#color-groups-status')).to_contain_text('Colores listos', timeout=90000)
            expect(page.locator('#color-region-warning')).to_be_hidden()
            # Recolour and restore the other disconnected region without losing the first edit.
            board = page.locator('#artboard').bounding_box()
            page.mouse.click(board['x'] + board['width'] * 165 / 240,
                             board['y'] + board['height'] * 110 / 160)
            page.locator('#region-color').fill('#dd3322')
            page.locator('#reset-color-region').click()
            page.locator('#settings-tab-color').click()
            with page.expect_download(timeout=90000) as downloaded:
                page.locator('#download-edited-png').click()
            edited = Path(folder) / 'edited.png'
            downloaded.value.save_as(edited)
            with Image.open(edited).convert('RGBA') as color:
                assert color.getpixel((35, 110)) == (19, 136, 238, 255)
                assert color.getpixel((165, 110))[:3] != (19, 136, 238)
                assert color.getpixel((60, 65))[:3] != (19, 136, 238)
            with page.expect_download(timeout=90000) as downloaded:
                page.locator('#download-edited-svg').click()
            svg_file = Path(folder) / 'edited.svg'
            downloaded.value.save_as(svg_file)
            svg_text = svg_file.read_text(encoding='utf-8')
            assert '#1388ee' in svg_text and '#b149ed' not in svg_text
            with page.expect_download(timeout=90000) as downloaded:
                page.locator('#download-edited-zip').click()
            edited_zip = Path(folder) / 'edited.zip'
            downloaded.value.save_as(edited_zip)
            with zipfile.ZipFile(edited_zip) as archive:
                name = next(n for n in archive.namelist() if n.endswith('-color-simplificado.png'))
                with Image.open(io.BytesIO(archive.read(name))).convert('RGBA') as color:
                    assert color.getpixel((35, 110)) == (19, 136, 238, 255)
                    assert color.getpixel((165, 110))[:3] != (19, 136, 238)

            # A region-only edit must also reach the guided-paint export.
            with page.expect_download(timeout=90000) as downloaded:
                page.locator('#download-paint-package').click()
            package = Path(folder) / 'paint.zip'
            downloaded.value.save_as(package)
            with zipfile.ZipFile(package) as archive:
                name = next(n for n in archive.namelist() if n.endswith('-color-guiado.svg'))
                root = ElementTree.fromstring(archive.read(name))
                image_node = root.find('{http://www.w3.org/2000/svg}image')
                href = image_node.get('{http://www.w3.org/1999/xlink}href')
                with Image.open(io.BytesIO(base64.b64decode(href.split(',', 1)[1]))).convert('RGBA') as guided:
                    assert guided.getpixel((35, 110)) == (19, 136, 238, 255)
                    assert guided.getpixel((165, 110))[:3] != (19, 136, 238)

            with page.expect_download(timeout=90000) as downloaded:
                page.locator('#save-project').click()
            project = Path(folder) / 'project.trazo'
            downloaded.value.save_as(project)
            page.locator('#region-color').fill('#dd3322')
            page.once('dialog', lambda dialog: dialog.accept())
            page.locator('#project-input').set_input_files(str(project))
            expect(page.locator('#color-groups-status')).to_contain_text('Colores restaurados', timeout=60000)
            page.locator('#settings-tab-color').click()
            with page.expect_download(timeout=90000) as downloaded:
                page.locator('#download-edited-png').click()
            downloaded.value.save_as(edited)
            with Image.open(edited).convert('RGBA') as color:
                assert color.getpixel((35, 110)) == (19, 136, 238, 255)
                assert color.getpixel((165, 110))[:3] != (19, 136, 238)
            # A point swallowed by a larger margin must not silently recolour
            # a different region or disappear from the saved edits.
            page.locator('#toggle-color-editor').click()
            page.locator('#reset-color-regions').click()
            page.locator('#color-groups-inset').select_option('0')
            expect(page.locator('#color-groups-status')).to_contain_text('Colores listos', timeout=90000)
            page.locator('#region-selection-toggle').click()
            board = page.locator('#artboard').bounding_box()
            page.mouse.click(board['x'] + board['width'] * 26 / 240,
                             board['y'] + board['height'] * 110 / 160)
            expect(page.locator('#selected-color-region')).to_be_visible()
            page.locator('#region-color').fill('#1388ee')
            page.locator('#color-groups-inset').select_option('3')
            expect(page.locator('#color-region-warning')).to_be_visible(timeout=90000)
            expect(page.locator('#download-edited-png')).to_be_disabled()
            page.locator('#color-groups-inset').select_option('0')
            expect(page.locator('#color-region-warning')).to_be_hidden(timeout=90000)
            expect(page.locator('#download-edited-png')).to_be_enabled()
            assert not errors, errors
            print('OK: region, hole, margin, SVG/PNG/ZIP, guided paint and project restore')
        finally:
            browser.close()


if __name__ == '__main__':
    main()
