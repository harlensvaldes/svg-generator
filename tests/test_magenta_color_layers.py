"""Color layers must remove chromatic ink without discarding dark fills."""
import io
import re
import unittest
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw
from skimage.measure import points_in_poly

from svg_generator import TraceOptions, convert_image
from svg_generator.color_regions import color_layer
from svg_generator.image import prepare_image


def sample():
    image = Image.new("RGB", (120, 90), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((12, 10, 106, 78), fill="#ee8800", outline="#ff00c8", width=4)
    draw.rectangle((30, 25, 48, 55), fill="#000000")
    draw.rectangle((65, 25, 83, 55), fill="#373737")
    draw.line((55, 18, 55, 70), fill="#f10ab8", width=3)
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def color_at(svg, x, y):
    """Interpret even-odd polygons from the simplified SVG at one point."""
    for path in ET.fromstring(svg):
        inside = False
        for part in path.get("d").split("M ")[1:]:
            values = list(map(float, re.findall(r"-?\d+(?:\.\d+)?", part)))
            vertices = np.asarray(list(zip(values[::2], values[1::2])))
            if len(vertices) >= 3 and points_in_poly(np.array([[x, y]]), vertices)[0]:
                inside = not inside
        if inside:
            return path.get("fill")
    return None


class MagentaColorLayersTests(unittest.TestCase):
    def test_png_removes_magenta_and_preserves_dark_fills_and_canvas(self):
        result = convert_image(sample(), TraceOptions(layer="colors", color_format="png", ink_mode="magenta", color_fill_under_ink=False))
        with Image.open(io.BytesIO(result.png)) as color:
            self.assertEqual(color.size, (120, 90))
            self.assertEqual(color.getpixel((35, 35)), (0, 0, 0, 255))
            self.assertEqual(color.getpixel((70, 35)), (55, 55, 55, 255))
            self.assertEqual(color.getpixel((20, 35)), (238, 136, 0, 255))
            self.assertEqual(color.getpixel((12, 35))[3], 0)
            self.assertEqual(color.getpixel((55, 35))[3], 0)
            self.assertEqual(color.getpixel((0, 0))[3], 0)
        self.assertEqual(result.report["colors"]["reconstructed_dark_pixels"], 0)

    def test_simplified_svg_removes_magenta_and_respects_protection_margin(self):
        prepared = prepare_image(sample(), TraceOptions(ink_mode="magenta"))
        common = dict(fill_under_ink=False, merge_distance=20, min_component_pixels=6, merge_island_pixels=48)
        original, _ = color_layer(prepared, inset_pixels=0, **common)
        protected, _ = color_layer(prepared, inset_pixels=2, **common)
        self.assertEqual(ET.fromstring(protected).get("viewBox"), "0 0 120 90")
        for svg in (original, protected):
            self.assertIsNone(color_at(svg, 12, 35))
            self.assertIsNone(color_at(svg, 55, 35))
            self.assertEqual(color_at(svg, 35, 35), "#000000")
            self.assertEqual(color_at(svg, 70, 35), "#373737")
            self.assertTrue(all(path.get("stroke") == "none" for path in ET.fromstring(svg)))
        self.assertEqual(color_at(original, 16, 35), "#ee8800")
        self.assertIsNone(color_at(protected, 16, 35))
        self.assertEqual(color_at(protected, 20, 35), "#ee8800")


if __name__ == "__main__":
    unittest.main()
