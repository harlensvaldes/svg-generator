"""Give the two prototype SVGs identical invisible corner guides."""
from pathlib import Path
from xml.etree import ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)
here = Path(__file__).resolve().parent
for source, target in (("prueba-linea-guiada.svg", "prueba-linea-anclada.svg"),
                       ("prueba-alineada.svg", "prueba-color-anclada.svg")):
    root = ET.parse(here / source).getroot()
    for index, (x, y, end) in enumerate(((0.5, 0.5, 0.6), (319.4, 239.5, 319.5)), 1):
        ET.SubElement(root, f"{{{SVG}}}path", {"id": f"anchor-{index}",
            "d": f"M {x} {y} L {end} {y}", "fill": "none", "stroke": "#ff0000",
            "stroke-width": "1", "stroke-linecap": "butt", "opacity": "0"})
    (here / target).write_text(ET.tostring(root, encoding="unicode"), encoding="utf-8")
