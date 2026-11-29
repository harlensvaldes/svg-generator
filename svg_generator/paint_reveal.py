"""Experimental VideoScribe reveal: embedded artwork and invisible brush guides."""
import base64
import io
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image
from scipy import ndimage

from .image import prepare_image
from .models import TraceOptions


SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)


def prepare_paint_image(data: bytes, *, ink_mode: str = "all") -> Image.Image:
    """Keep the original artwork, removing a white background connected to the edge.

    Original alpha is preserved. When magenta was selected as ink, turn the
    detected pixels black so the second layer does not repaint pink outlines.
    """
    prepared = prepare_image(data, TraceOptions(ink_mode=ink_mode))
    rgba = prepared.rgba.copy()
    height, width = prepared.alpha.shape
    border_alpha = np.concatenate((prepared.alpha[0], prepared.alpha[-1],
                                   prepared.alpha[:, 0], prepared.alpha[:, -1]))
    if np.count_nonzero(border_alpha == 0) < len(border_alpha) / 2:
        white = np.all(prepared.rgb >= 245, axis=2) & (prepared.alpha > 0)
        edge = np.zeros((height, width), dtype=bool)
        edge[0, :] = edge[-1, :] = True
        edge[:, 0] = edge[:, -1] = True
        if np.count_nonzero(white & edge) >= 0.6 * np.count_nonzero(edge):
            outside = ndimage.binary_propagation(white & edge, mask=white)
            rgba[outside, 3] = 0
    if ink_mode == "magenta":
        rgba[prepared.mask, :3] = 0
    return Image.fromarray(rgba, "RGBA")


def _anchors(root, width, height):
    # VideoScribe Legacy sizes SVGs by their drawing geometry. Matching tiny
    # transparent paths at the canvas corners make both layer bounds equal.
    for index, (x, y, end) in enumerate(((0.5, 0.5, 0.6),
                                         (width-0.6, height-0.5, width-0.5)), 1):
        ET.SubElement(root, f"{{{SVG}}}path", {"id": f"paint-anchor-{index}",
            "d": f"M {x:g} {y:g} L {end:g} {y:g}", "fill": "none", "stroke": "#ff0000",
            "stroke-width": "1", "stroke-linecap": "butt", "opacity": "0"})


def _image_svg(image, bbox):
    width, height = image.size
    left, top, right, bottom = bbox
    data = io.BytesIO()
    image.crop(bbox).save(data, format="PNG")
    root = ET.Element(f"{{{SVG}}}svg", {"width": f"{width}px", "height": f"{height}px",
                                         "viewBox": f"0 0 {width} {height}", "version": "1.1"})
    ET.SubElement(root, f"{{{SVG}}}image", {"x": str(left), "y": str(top),
        "width": str(right-left), "height": str(bottom-top),
        f"{{{XLINK}}}href": "data:image/png;base64," + base64.b64encode(data.getvalue()).decode("ascii")})
    return root


def paint_reveal_svg(image: Image.Image, *, brush_width: int = 24):
    """Embed the full RGBA image and sweep each visible row band with guides.

    Guides cover every nontransparent pixel, including disconnected details.
    This describes a VideoScribe-specific reveal, not a standard SVG animation.
    """
    if type(brush_width) is not int or not 1 <= brush_width <= 128:
        raise ValueError("El tamaño del pincel debe ser un entero entre 1 y 128 px.")
    rgba = image.convert("RGBA")
    width, height = rgba.size
    if not width or not height or width * height > 16_000_000:
        raise ValueError("El tamaño de la imagen no es compatible.")
    visible = np.asarray(rgba)[:, :, 3] > 0
    if not visible.any():
        raise ValueError("La imagen no contiene píxeles visibles para pintar.")
    # VideoScribe may size a raster <image> by the whole embedded rectangle,
    # while it sizes vector strokes by their visible bounds. Tighten only the
    # embedded PNG, preserving its original coordinates and the SVG viewBox.
    left, top_image, right, bottom_image = rgba.getchannel("A").getbbox()
    root = _image_svg(rgba, (left, top_image, right, bottom_image))
    count = 0
    for top in range(top_image, bottom_image, brush_width):
        bottom = min(top + brush_width, bottom_image)
        columns = np.any(visible[top:bottom], axis=0)
        changes = np.diff(np.r_[False, columns, False].astype(np.int8))
        starts = np.flatnonzero(changes == 1)
        ends = np.flatnonzero(changes == -1)
        y = (top + bottom) / 2
        for start, end in zip(starts, ends):
            count += 1
            if count > 20_000:
                raise ValueError("La imagen necesita demasiadas guías; aumenta el tamaño del pincel.")
            ET.SubElement(root, f"{{{SVG}}}path", {"id": f"paint-guide-{count:05d}",
                "d": f"M {start} {y:g} L {end} {y:g}", "fill": "none", "stroke": "#ff0000",
                "stroke-width": str(bottom - top), "stroke-linecap": "butt", "opacity": "0"})
    _anchors(root, width, height)
    return ET.tostring(root, encoding="unicode"), {"guide_count": count, "brush_width": brush_width}


def paint_outline_svg(image: Image.Image, mask: Image.Image, strokes_svg: bytes):
    """Use the original ink pixels as artwork and the engine paths as guides.

    The caller must validate the SVG and confirm its canvas and the mask match.
    Both exported images use the complete artwork's bounds and canvas.
    """
    rgba = image.convert("RGBA")
    if rgba.size != mask.size:
        raise ValueError("La máscara no coincide con el lienzo de la imagen.")
    bbox = rgba.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError("La imagen no contiene píxeles visibles para pintar.")
    pixels = np.asarray(rgba).copy()
    ink = (np.asarray(mask.convert("L")) < 128) & (pixels[:, :, 3] > 0)
    if not ink.any():
        raise ValueError("La máscara no contiene trazos visibles.")
    pixels[:, :, :3] = 0
    pixels[~ink, 3] = 0
    root = _image_svg(Image.fromarray(pixels, "RGBA"), bbox)
    traces = ET.fromstring(strokes_svg)
    for path in traces:
        path.set("opacity", "0")
        root.append(path)
    _anchors(root, *rgba.size)
    return ET.tostring(root, encoding="unicode")
