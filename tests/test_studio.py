"""Integration checks for the local Studio's engine adapter."""

import base64
import io
import unittest
import zipfile
from xml.etree import ElementTree

from PIL import Image, ImageDraw

from studio.app import _convert
from svg_generator import ConversionError


def image_bytes():
    image = Image.new("RGB", (100, 120), "white")
    ImageDraw.Draw(image).ellipse((15, 15, 85, 85), outline="black", fill="#f4bc77", width=3)
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


class StudioTests(unittest.TestCase):
    def test_layers_and_zip_are_aligned_and_consistent(self):
        result = _convert(image_bytes(), 55, None, "trace", True, .65, 6)
        self.assertEqual((result["width"], result["height"]), (100, 120))
        self.assertEqual(set(result["files"]), {"trazos.svg", "color.png", "sombras.png"})
        root = ElementTree.fromstring(base64.b64decode(result["files"]["trazos.svg"]["data"]))
        self.assertEqual(root.get("viewBox"), "0 0 100 120")
        for name in ("color.png", "sombras.png"):
            with Image.open(io.BytesIO(base64.b64decode(result["files"][name]["data"]))) as image:
                self.assertEqual(image.size, (100, 120))
                self.assertEqual(image.getpixel((0, 0))[3], 0)
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(result["zip"]))) as archive:
            self.assertEqual(set(archive.namelist()), set(result["files"]))
            for name in archive.namelist():
                self.assertEqual(archive.read(name), base64.b64decode(result["files"][name]["data"]))

    def test_simplification_is_applied_and_rejects_invalid_values(self):
        detailed = _convert(image_bytes(), 55, None, "trace", False, .65, 6, 0)
        simplified = _convert(image_bytes(), 55, None, "trace", False, .65, 6, 2)
        detailed_svg = base64.b64decode(detailed["files"]["trazos.svg"]["data"])
        simplified_svg = base64.b64decode(simplified["files"]["trazos.svg"]["data"])
        self.assertLess(len(simplified_svg), len(detailed_svg))
        with self.assertRaises(ValueError):
            _convert(image_bytes(), 55, None, "trace", False, .65, 6, -1)

    def test_optional_shadows_and_invalid_input(self):
        result = _convert(image_bytes(), None, None, "trace", False, .65, 6)
        self.assertEqual(set(result["files"]), {"trazos.svg", "color.png"})
        with self.assertRaises(ConversionError):
            _convert(b"not an image", None, None, "trace", False, .65, 6)


if __name__ == "__main__":
    unittest.main()
