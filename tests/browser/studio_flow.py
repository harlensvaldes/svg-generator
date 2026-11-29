"""Optional end-to-end smoke test. Run against an already running Studio server."""

import argparse
import base64
import io
import re
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image
from playwright.sync_api import expect, sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8765", help="Running Studio URL")
    parser.add_argument("--browser-executable", help="Optional Chromium-compatible executable")
    parser.add_argument("--image", type=Path, help="Optional PNG or JPEG; defaults to Studio's sample image")
    parser.add_argument("--ink-mode", choices=("all", "neutral", "magenta"), help="Optional ink mode")
    parser.add_argument("--simulate-color-disconnect", action="store_true", help="Fail the first color request and verify retry")
    parser.add_argument("--screenshots", type=Path, help="Optional directory for screenshots")
    parser.add_argument("--paint-output", type=Path, help="Optional path for the tested guided-paint ZIP")
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="trazostudio-browser-") as temporary, sync_playwright() as p:
        launch = {"headless": True}
        if args.browser_executable:
            launch["executable_path"] = args.browser_executable
        browser = p.chromium.launch(**launch)
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 900}, accept_downloads=True)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.add_init_script("""const originalFetch = window.fetch;
                window.fetch = function(url, options) {
                    if (url === '/api/jobs' && options?.body instanceof FormData)
                        window.testSubmittedStrokeOrder = options.body.get('stroke_order');
                    if (url === '/api/color-groups' && options?.body instanceof FormData)
                        window.testSubmittedColorInk = options.body.get('ink_mode');
                    return originalFetch.apply(this, arguments);
                };""")
            page.goto(args.url, wait_until="networkidle")
            print("Cargando imagen de prueba", flush=True)
            if args.image:
                expected_size = Image.open(args.image).size
                page.locator("#file-input").set_input_files(str(args.image.resolve()))
                expect(page.locator("#canvas-dimensions")).to_have_text(
                    f"{expected_size[0]} × {expected_size[1]} px", timeout=30000
                )
            else:
                expect(page.locator("#canvas-dimensions")).to_have_text(re.compile(r"^\d+ × \d+ px$"), timeout=30000)
                expected_size = tuple(map(int, re.findall(r"\d+", page.locator("#canvas-dimensions").inner_text())))
            if args.ink_mode:
                page.locator("#view-tab-mask").click()
                page.locator("#ink-mode").select_option(args.ink_mode)
            page.locator("#stroke-advanced-toggle").click()
            page.locator("#stroke-order").select_option("width")
            page.locator("#generate").focus()
            page.keyboard.press("Enter")
            page.get_by_text("Capas generadas", exact=True).wait_for(timeout=90000)
            assert page.evaluate("window.testSubmittedStrokeOrder") == "width", "Width ordering was not submitted"
            print("Capas generadas", flush=True)

            page.locator("#view-tab-original").focus()
            page.keyboard.press("ArrowRight")
            expect(page.locator("#view-tab-mask")).to_have_attribute("aria-selected", "true")
            assert page.evaluate("document.activeElement.id") == "view-tab-mask"
            page.keyboard.press("ArrowRight")
            expect(page.locator("#view-tab-result")).to_have_attribute("aria-selected", "true")
            page.keyboard.press("ArrowRight")
            expect(page.locator("#view-tab-animation")).to_have_attribute("aria-selected", "true")
            page.keyboard.press("ArrowLeft")
            expect(page.locator("#view-tab-result")).to_have_attribute("aria-selected", "true")

            page.locator("#toggle-color-editor").focus()
            page.keyboard.press("Enter")
            expect(page.locator("#color-groups-panel")).to_be_visible()
            if args.simulate_color_disconnect:
                def disconnect_once(route):
                    route.abort("failed")
                    page.unroute("**/api/color-groups", disconnect_once)
                page.route("**/api/color-groups", disconnect_once)
            page.locator("#analyze-color-groups").focus()
            page.keyboard.press("Enter")
            expect(page.locator("#color-groups-status")).to_be_focused()
            if args.simulate_color_disconnect:
                expect(page.locator("#color-groups-status")).to_contain_text("servidor de Studio", timeout=30000)
                page.get_by_role("button", name="Reintentar análisis").click()
            page.locator("#color-groups-results").wait_for(state="visible", timeout=180000)
            if args.ink_mode:
                assert page.evaluate("window.testSubmittedColorInk") == args.ink_mode, "Unexpected color analysis ink mode"
            print("Colores analizados", flush=True)
            if args.screenshots:
                page.screenshot(path=str(args.screenshots / "groups-desktop.png"))
            page.locator("#color-groups-inset").select_option("3")
            focused_group = page.locator("#color-groups-list .color-groups-info").first
            focused_name = focused_group.get_attribute("aria-label")
            focused_group.focus()
            expect(page.locator("#color-groups-status")).to_contain_text("Colores listos", timeout=180000)
            remaining_group = page.get_by_role("button", name=focused_name, exact=True)
            if remaining_group.count():
                expect(remaining_group).to_be_focused()
            else:
                expect(page.locator("#color-groups-status")).to_be_focused()
            picker = page.locator("#color-groups-list input[type=color]").first
            edited_color = "#13aaf5" if picker.input_value().lower() != "#13aaf5" else "#ed28ba"
            picker.fill(edited_color)
            page.get_by_role("tab", name="Color", exact=True).click()
            edited_button = page.locator("#download-edited-zip")
            expect(edited_button).to_be_enabled(timeout=180000)
            print("Margen actualizado", flush=True)
            with page.expect_download(timeout=180000) as downloaded:
                edited_button.click()
            edited_zip = Path(temporary) / "edited.zip"
            downloaded.value.save_as(edited_zip)
            with zipfile.ZipFile(edited_zip) as archive:
                names = archive.namelist()
                svg_names = [n for n in names if n.endswith("-color-simplificado.svg")]
                png_names = [n for n in names if n.endswith("-color-simplificado.png")]
                assert len(svg_names) == len(png_names) == 1, names
                assert any(n.endswith("-trazos.svg") for n in names), names
                svg = archive.read(svg_names[0]).decode("utf-8")
                assert edited_color in svg.lower(), "Edited color missing from SVG"
                edited_image = Image.open(io.BytesIO(archive.read(png_names[0]))).convert("RGBA")
                assert edited_image.size == expected_size, (edited_image.size, expected_size)
                expected_rgb = tuple(bytes.fromhex(edited_color[1:]))
                assert any(rgba[:3] == expected_rgb and rgba[3] for _, rgba in edited_image.getcolors(edited_image.width * edited_image.height)), "Edited color missing from PNG"

            with page.expect_download(timeout=180000) as downloaded:
                page.locator("#download-paint-package").click()
            paint_zip = Path(temporary) / "paint.zip"
            downloaded.value.save_as(paint_zip)
            if args.paint_output:
                args.paint_output.parent.mkdir(parents=True, exist_ok=True)
                args.paint_output.write_bytes(paint_zip.read_bytes())
            with zipfile.ZipFile(paint_zip) as archive:
                names = archive.namelist()
                line_name = next(n for n in names if n.endswith("-linea-guiada.svg"))
                color_name = next(n for n in names if n.endswith("-color-guiado.svg"))
                line_root = ElementTree.fromstring(archive.read(line_name))
                color_root = ElementTree.fromstring(archive.read(color_name))
                assert line_root.get("viewBox") == color_root.get("viewBox")
                picture = color_root.find("{http://www.w3.org/2000/svg}image")
                href = picture.get("{http://www.w3.org/1999/xlink}href")
                guided_color = Image.open(io.BytesIO(base64.b64decode(href.split(",", 1)[1]))).convert("RGBA")
                assert any(rgba[:3] == expected_rgb and rgba[3] for _, rgba in guided_color.getcolors(guided_color.width * guided_color.height)), "Edited color missing from guided paint"
            print("Pintado con paleta editada verificado", flush=True)

            with page.expect_download(timeout=180000) as downloaded:
                page.get_by_role("button", name="Exportar capas originales").click()
            original_zip = Path(temporary) / "original.zip"
            downloaded.value.save_as(original_zip)
            print("ZIP descargados", flush=True)
            with zipfile.ZipFile(original_zip) as archive:
                names = [n for n in archive.namelist() if n.endswith("-color.png")]
                assert len(names) == 1, archive.namelist()
                original = Image.open(io.BytesIO(archive.read(names[0]))).convert("RGBA")
                assert original.size == expected_size and original.tobytes() != edited_image.tobytes()

            with page.expect_download(timeout=180000) as downloaded:
                page.locator("#save-project").click()
            project = Path(temporary) / "project.trazo"
            downloaded.value.save_as(project)
            print("Proyecto guardado", flush=True)
            # Diverge from the saved state so restoration cannot pass by accident.
            picker.fill("#ed28ba" if edited_color != "#ed28ba" else "#13aaf5")
            page.locator("#color-groups-inset").select_option("0")
            expect(page.locator("#color-groups-status")).to_contain_text("Colores listos", timeout=180000)
            page.get_by_role("tab", name="Trazos", exact=True).click()
            page.locator("#stroke-order").select_option("proximity")
            page.once("dialog", lambda dialog: dialog.accept())
            page.locator("#project-input").set_input_files(str(project))
            expect(page.locator("#stroke-order")).to_have_value("width", timeout=60000)
            expect(page.locator("#color-groups-inset")).to_have_value("3", timeout=60000)
            expect(page.locator("#color-groups-list input[type=color]").first).to_have_value(edited_color, timeout=60000)
            print("Proyecto restaurado", flush=True)

            page.set_viewport_size({"width": 800, "height": 900})
            expect(page.locator("#view-tab-result")).to_have_attribute("aria-selected", "true")
            if args.screenshots:
                page.screenshot(path=str(args.screenshots / "viewport-800-sidebars.png"))
            page.locator("#view-tab-result").click(timeout=5000)
            if not page.locator("#color-groups-panel").is_visible():
                for panel in ("#left-panel-toggle", "#right-panel-toggle"):
                    if page.locator(panel).get_attribute("aria-expanded") == "true":
                        page.locator(panel).click()
                page.locator("#toggle-color-editor").click()
            if args.screenshots:
                page.screenshot(path=str(args.screenshots / "groups-800.png"))
            assert not errors, errors
            print("OK: keyboard, color analysis, edited and original ZIPs, project restoration")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
