"""Render actual SVGs and record independent Chromium observations.

Review helper, not a runtime dependency. Requires Pillow and Playwright with
Chromium installed. Run from the repository root after the two CLI conversions.
"""

import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright


def main():
    root = Path("examples/shadows")
    source = root / "designer-shadows.svg"
    tree = ET.fromstring(source.read_text(encoding="utf-8"))
    for path in list(tree):
        if not path.get("id", "").startswith("shadow-"):
            tree.remove(path)
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    (root / "designer-shadows-only.svg").write_text(
        ET.tostring(tree, encoding="unicode") + "\n", encoding="utf-8")
    observations = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1024, "height": 1536}, device_scale_factor=1)
        for name in ("designer-drawing", "designer-shadows", "designer-shadows-only"):
            svg = (root / (name + ".svg")).read_text(encoding="utf-8")
            page.set_content('<html><body style="margin:0;background:white">' + svg + '</body></html>')
            page.locator("svg").screenshot(path=str(root / (name + ".png")))
            observations[name] = page.evaluate("""() => {
                const paths = [...document.querySelectorAll('path')];
                return {
                    path_count: paths.length,
                    drawn_length: paths.reduce((sum,p) => sum+p.getTotalLength(), 0),
                    invalid_paths: paths.filter(p => !Number.isFinite(p.getTotalLength()) || p.getTotalLength() <= 0).length,
                    clipped_paths: paths.filter(p => {
                        const box=p.getBBox(), r=+p.getAttribute('stroke-width')/2;
                        return box.x-r < -0.01 || box.y-r < -0.01 ||
                               box.x+box.width+r > 1024.01 || box.y+box.height+r > 1536.01;
                    }).length
                };
            }""")
            observations[name]["svg_sha256"] = hashlib.sha256(svg.encode("utf-8")).hexdigest()
        observations["renderer"] = "Chromium " + browser.version
        browser.close()
    drawing = ET.fromstring((root / "designer-drawing.svg").read_text(encoding="utf-8"))
    combined = ET.fromstring(source.read_text(encoding="utf-8"))
    observations["drawing_paths_unchanged"] = (
        [p.attrib for p in drawing] == [p.attrib for p in list(combined)[:len(drawing)]])
    original = Image.open("examples/referencias/designer/Designer.png").convert("L")
    shadows = Image.open(root / "designer-shadows-only.png").convert("L")
    overlap = sum(a < 128 and b < 245 for a, b in zip(original.tobytes(), shadows.tobytes()))
    observations["shadow_pixels_over_source_dark_ink"] = overlap
    observations["videoscribe"] = "Import and animation pending for these exact files."
    (root / "browser-validation.json").write_text(json.dumps(observations, indent=2) + "\n", encoding="utf-8")
    canvas = Image.new("RGB", (1536, 820), "#f2f4f6")
    draw = ImageDraw.Draw(canvas)
    for i, (label, filename) in enumerate((
        ("Original", Path("examples/referencias/designer/Designer.png")),
        ("Motor: dibujo", root / "designer-drawing.png"),
        ("Motor: dibujo + sombras", root / "designer-shadows.png"),
    )):
        image = Image.open(filename).convert("RGB")
        image.thumbnail((500, 768))
        canvas.paste(image, (i*512 + (512-image.width)//2, 40))
        draw.text((i*512+20, 14), label, fill="#172733")
    canvas.save(root / "comparison.png")
    print(json.dumps(observations, indent=2))


if __name__ == "__main__":
    main()
