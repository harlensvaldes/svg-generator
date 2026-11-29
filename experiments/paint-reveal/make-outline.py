"""Build an experimental raster-outline SVG with invisible centerline guides."""
import base64
import io
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image

SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)

here = Path(__file__).resolve().parent
source = Image.open(here / "prueba-original.png").convert("RGBA")
rgba = np.asarray(source).copy()
ink = (rgba[:, :, 3] > 0) & np.all(rgba[:, :, :3] < 100, axis=2)
rgba[~ink, 3] = 0
outline = Image.fromarray(rgba)
left, top, right, bottom = source.getchannel("A").getbbox()
data = io.BytesIO()
outline.crop((left, top, right, bottom)).save(data, format="PNG")
root = ET.Element(f"{{{SVG}}}svg", {"width": "320px", "height": "240px", "viewBox": "0 0 320 240"})
ET.SubElement(root, f"{{{SVG}}}image", {"x": str(left), "y": str(top), "width": str(right-left),
    "height": str(bottom-top), f"{{{XLINK}}}href": "data:image/png;base64," + base64.b64encode(data.getvalue()).decode("ascii")})
traces = ET.parse(here / "prueba-trazos.svg").getroot()
for path in traces.findall(f"{{{SVG}}}path"):
    path.set("opacity", "0")
    root.append(path)
(here / "prueba-linea-guiada.svg").write_text(ET.tostring(root, encoding="unicode"), encoding="utf-8")
