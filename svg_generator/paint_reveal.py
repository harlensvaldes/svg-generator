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


def prepare_paint_image(data: bytes, *, ink_mode: str = "all", _prepared=None) -> Image.Image:
    """Keep the original artwork, removing a white background connected to the edge.

    Original alpha is preserved. When magenta was selected as ink, turn the
    detected pixels black so the second layer does not repaint pink outlines.
    """
    prepared = _prepared if _prepared is not None else prepare_image(data, TraceOptions(ink_mode=ink_mode))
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


def paint_reveal_svg(image: Image.Image, *, brush_width: int = 24, ink_mask: Image.Image | None = None,
                     artwork_bbox: tuple[int, int, int, int] | None = None):
    """Embed color and paint neighboring areas in varied directions.

    Guides cover every nontransparent pixel, including disconnected details.
    If provided, ink_mask and a two-pixel protection around it become transparent
    while retaining the original image bounds to align with the outline SVG.
    This describes a VideoScribe-specific reveal, not a standard SVG animation.
    """
    if type(brush_width) is not int or not 1 <= brush_width <= 128:
        raise ValueError("El tamaño del pincel debe ser un entero entre 1 y 128 px.")
    rgba = image.convert("RGBA")
    width, height = rgba.size
    if not width or not height or width * height > 16_000_000:
        raise ValueError("El tamaño de la imagen no es compatible.")
    bbox = rgba.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError("La imagen no contiene píxeles visibles para pintar.")
    if artwork_bbox is not None:
        left, top, right, bottom = artwork_bbox
        if not (0 <= left <= bbox[0] and 0 <= top <= bbox[1]
                and bbox[2] <= right <= width and bbox[3] <= bottom <= height):
            raise ValueError("El color editado excede los límites de la imagen original.")
        bbox = artwork_bbox
    if ink_mask is not None:
        if ink_mask.size != rgba.size:
            raise ValueError("La máscara no coincide con el lienzo de la imagen.")
        pixels = np.asarray(rgba).copy()
        ink = np.asarray(ink_mask.convert("L")) < 128
        protected = ndimage.binary_dilation(ink, structure=np.ones((5, 5), dtype=bool))
        pixels[protected, 3] = 0
        rgba = Image.fromarray(pixels, "RGBA")
    visible = np.asarray(rgba)[:, :, 3] > 0
    if not visible.any():
        raise ValueError("No queda color visible después de separar los trazos.")
    # VideoScribe may size a raster <image> by the whole embedded rectangle,
    # while it sizes vector strokes by their visible bounds. Tighten only the
    # embedded PNG, preserving its original coordinates and the SVG viewBox.
    left, top_image, right, bottom_image = bbox
    root = _image_svg(rgba, (left, top_image, right, bottom_image))
    count = 0
    # Work on neighboring patches instead of sweeping the full illustration.
    # Alternate horizontal/vertical patches and reverse each successive pass.
    # Every pass still covers an exact rectangle, even at the canvas edges.
    span = max(right - left, bottom_image - top_image)
    tile = min(4 * brush_width, max(2 * brush_width, (span + 1) // 2))
    for row, top in enumerate(range(top_image, bottom_image, tile)):
        bottom = min(top + tile, bottom_image)
        columns = list(enumerate(range(left, right, tile)))
        if row % 2:
            columns.reverse()
        for column, xleft in columns:
            xright = min(xleft + tile, right)
            vertical = (row + column) % 2 == 1
            band_start, band_end = (xleft, xright) if vertical else (top, bottom)
            for band_index, start in enumerate(range(band_start, band_end, brush_width)):
                end = min(start + brush_width, band_end)
                occupied = (np.any(visible[top:bottom, start:end], axis=1) if vertical
                            else np.any(visible[start:end, xleft:xright], axis=0))
                changes = np.diff(np.r_[False, occupied, False].astype(np.int8))
                offset = top if vertical else xleft
                runs = list(zip(np.flatnonzero(changes == 1) + offset,
                                np.flatnonzero(changes == -1) + offset))
                reverse = (band_index + row + column) % 2 == 1
                if reverse:
                    runs.reverse()
                for lo, hi in runs:
                    a, b = (hi, lo) if reverse else (lo, hi)
                    center = (start + end) / 2
                    path = (f"M {center:g} {a} L {center:g} {b}" if vertical
                            else f"M {a} {center:g} L {b} {center:g}")
                    count += 1
                    if count > 20_000:
                        raise ValueError("La imagen necesita demasiadas guías; aumenta el tamaño del pincel.")
                    ET.SubElement(root, f"{{{SVG}}}path", {"id": f"paint-guide-{count:05d}",
                        "d": path, "fill": "none", "stroke": "#ff0000",
                        "stroke-width": str(end - start), "stroke-linecap": "butt", "opacity": "0"})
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
