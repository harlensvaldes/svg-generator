"""Exercise edited-color GIF export against an already running Studio server."""

import argparse
import io
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import expect, sync_playwright


def count_near(image, target, tolerance=24):
    """GIF quantization can alter RGB slightly, so compare with a tolerance."""
    return sum(
        count for count, rgb in image.convert("RGB").getcolors(image.width * image.height)
        if all(abs(channel - wanted) <= tolerance for channel, wanted in zip(rgb, target))
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8765")
    parser.add_argument("--browser-executable", help="Optional Chromium-compatible executable")
    args = parser.parse_args()

    with tempfile.TemporaryDirectory(prefix="trazostudio-gif-") as temporary, sync_playwright() as p:
        fixture = Path(temporary) / "two-colors.png"
        image = Image.new("RGB", (640, 480), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((60, 100, 270, 380), fill="#e23d31", outline="black", width=8)
        draw.ellipse((360, 100, 580, 380), fill="#27ad48", outline="black", width=8)
        image.save(fixture)

        launch = {"headless": True}
        if args.browser_executable:
            launch["executable_path"] = args.browser_executable
        browser = p.chromium.launch(**launch)
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 900}, accept_downloads=True)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(args.url, wait_until="networkidle")
            page.locator("#file-input").set_input_files(str(fixture))
            expect(page.locator("#canvas-dimensions")).to_contain_text("640")
            page.locator("#generate").click()
            page.get_by_text("Capas generadas", exact=True).wait_for(timeout=90000)
            page.locator("#toggle-color-editor").click()
            page.locator("#analyze-color-groups").click()
            page.locator("#color-groups-results").wait_for(state="visible", timeout=180000)

            rows = page.locator(".color-groups-row")
            assert rows.count() >= 2, "The two-colored fixture did not produce two editable groups"
            red = (226, 61, 49)
            def red_distance(row):
                value = row.locator('input[type="color"]').input_value().lstrip("#")
                channels = bytes.fromhex(value)
                return sum((actual - wanted) ** 2 for actual, wanted in zip(channels, red))

            row = min((rows.nth(i) for i in range(rows.count())), key=red_distance)
            selected = row.locator(".color-groups-info")
            picker = row.locator('input[type="color"]')
            picker.fill("#13aaf5")
            selected.click()
            expect(selected).to_have_attribute("aria-pressed", "true")
            page.locator("#view-tab-animation").click()
            page.locator("#open-animation-export").click()
            page.locator("#animation-format").select_option("gif")
            page.locator("#animation-duration").select_option("6")
            page.locator("#animation-resolution").select_option("320")
            page.locator("#animation-export-hand").uncheck()
            with page.expect_download(timeout=180000) as download:
                page.locator("#animation-export-start").click()
            gif_bytes = Path(download.value.path()).read_bytes()
            with Image.open(io.BytesIO(gif_bytes)) as gif:
                assert gif.format == "GIF" and gif.size == (320, 240), (gif.format, gif.size)
                assert gif.n_frames > 1, "Expected an animated GIF"
                gif.seek(0)
                first = gif.convert("RGB")
                gif.seek(gif.n_frames - 1)
                final = gif.convert("RGB")
                assert count_near(final, (19, 170, 245)) > 1000, "Edited color absent from final frame"
                assert count_near(first, (19, 170, 245)) < 20, "Color appeared before the drawing was complete"
                assert count_near(final, (39, 173, 72)) > 1000, "Other color was dimmed or lost"
                assert count_near(final, (177, 73, 237), tolerance=30) < 5, "Selection highlight leaked into GIF"

            page.locator("#view-tab-result").click()
            expect(picker).to_have_value("#13aaf5")
            expect(selected).to_have_attribute("aria-pressed", "true")
            assert not errors, errors
            print("OK: edited and unselected colors, animation frames, 320x240 GIF and editor state")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
