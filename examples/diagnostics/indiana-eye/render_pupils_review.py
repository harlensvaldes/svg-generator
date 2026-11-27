"""Render actual circle paths with Chromium; run from the repository root.

Review helper requiring Pillow and Playwright with Chromium, outside runtime deps.
"""

import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright


def main():
    root = Path("examples/diagnostics/indiana-eye")
    report = json.loads((root/"circular-pupils.json").read_text(encoding="utf-8"))
    assert report["pupils"]["count"] == 2 and report["pupils"]["highlight_count"] == 2
    svg = (root/"indiana-circular-pupils.svg").read_text(encoding="utf-8")
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width":1376,"height":768},device_scale_factor=1)
        page.set_content('<html><body style="margin:0;background:white">'+svg+'</body></html>')
        page.locator("svg").screenshot(path=str(root/"indiana-circular-pupils.png"))
        validation = page.evaluate("""() => {
            const paths=[...document.querySelectorAll('path')];
            return {
                path_count:paths.length,
                invalid_paths:paths.filter(p=>!Number.isFinite(p.getTotalLength())||p.getTotalLength()<=0).length,
                discs:paths.filter(p=>p.id.startsWith('pupil-')).map(p=>({
                    id:p.id,color:p.getAttribute('stroke'),length:p.getTotalLength(),
                    arcs:p.getAttribute('d').split('A').length-1,fill:p.getAttribute('fill')
                }))
            };
        }""")
        validation["renderer"] = "Chromium "+browser.version
        tree = ET.fromstring(svg)
        tree.set("viewBox","650 145 90 55")
        tree.set("width","720px")
        tree.set("height","440px")
        page.set_viewport_size({"width":720,"height":440})
        page.set_content('<html><body style="margin:0;background:white">'+ET.tostring(tree,encoding="unicode")+'</body></html>')
        page.locator("svg").screenshot(path=str(root/"circular-pupils-eyes.png"))
        browser.close()
    image = Image.open(root/"indiana-circular-pupils.png").convert("RGB")
    validation["samples"] = []
    for pupil in report["pupils"]["details"]:
        cx,cy = pupil["center"]
        hx,hy,_ = pupil["highlight"]
        # SVG pixels occupy [i,i+1], with centres at i+0.5.
        black = image.getpixel((math.floor(cx),math.floor(cy)))
        white = image.getpixel((math.floor(hx),math.floor(hy)))
        validation["samples"].append({"center_color":black,"highlight_color":white})
        assert max(black) < 40 and min(white) > 210
    assert validation["invalid_paths"] == 0
    validation["svg_sha256"] = hashlib.sha256(svg.encode("utf-8")).hexdigest()
    validation["videoscribe"] = "Import and animation of exact circular arcs pending for this SVG."
    (root/"circular-pupils-validation.json").write_text(json.dumps(validation,indent=2)+"\n",encoding="utf-8")
    canvas = Image.new("RGB",(2176,484),"#eef1f5")
    draw = ImageDraw.Draw(canvas)
    for x,name,label in (
        (4,"eyes-source.png","Original (8x)"),
        (728,"eyes-svg.png","Trazado anterior"),
        (1452,"circular-pupils-eyes.png","Pupilas circulares con brillo"),
    ):
        canvas.paste(Image.open(root/name).convert("RGB"),(x,36))
        draw.text((x+8,12),label,fill="#172733")
    canvas.save(root/"circular-pupils-comparison.png")
    print(json.dumps(validation,indent=2))


if __name__ == "__main__":
    main()
