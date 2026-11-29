"""The paint-reveal SVG must retain the picture and describe complete guides."""
import base64
import asyncio
import io
import unittest
import zipfile
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw
from fastapi import HTTPException, UploadFile

from svg_generator.paint_reveal import paint_outline_svg, paint_reveal_svg, prepare_paint_image
from studio.app import _convert, paint_reveal


class PaintRevealTests(unittest.TestCase):
    def sample(self):
        image = Image.new("RGBA", (90, 70), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.rectangle((12, 10, 65, 58), fill="#f08020", outline="#000000", width=3)
        draw.rectangle((30, 25, 42, 40), fill=(0, 0, 0, 0))
        draw.rectangle((78, 3, 79, 4), fill="#0088aa")
        return image

    def test_svg_embeds_picture_and_invisible_guides_cover_every_visible_pixel(self):
        image = self.sample()
        svg, report = paint_reveal_svg(image, brush_width=12)
        root = ET.fromstring(svg)
        self.assertEqual(root.get("viewBox"), "0 0 90 70")
        picture = root.find("{http://www.w3.org/2000/svg}image")
        embedded = picture.get("{http://www.w3.org/1999/xlink}href")
        self.assertTrue(embedded.startswith("data:image/png;base64,"))
        decoded = Image.open(io.BytesIO(base64.b64decode(embedded.split(",", 1)[1])))
        bbox = image.getchannel("A").getbbox()
        self.assertEqual(tuple(map(int, (picture.get("x"), picture.get("y"),
            picture.get("width"), picture.get("height")))),
            (bbox[0], bbox[1], bbox[2] - bbox[0], bbox[3] - bbox[1]))
        np.testing.assert_array_equal(np.asarray(decoded), np.asarray(image.crop(bbox)))
        guides = [path for path in root.findall("{http://www.w3.org/2000/svg}path")
                  if path.get("id", "").startswith("paint-guide-")]
        anchors = [path for path in root.findall("{http://www.w3.org/2000/svg}path")
                   if path.get("id", "").startswith("paint-anchor-")]
        self.assertEqual(len(anchors), 2)
        self.assertTrue(all(path.get("opacity") == "0" for path in anchors))
        self.assertEqual(report["guide_count"], len(guides))
        self.assertGreater(len(guides), 1)
        covered = np.zeros((70, 90), bool)
        for guide in guides:
            self.assertEqual(guide.get("opacity"), "0")
            self.assertEqual(guide.get("stroke-linecap"), "butt")
            parts = guide.get("d").split()
            self.assertEqual((parts[0], parts[3]), ("M", "L"))
            x0, y, x1, y1 = map(float, (parts[1], parts[2], parts[4], parts[5]))
            width = float(guide.get("stroke-width"))
            self.assertEqual(y, y1)
            self.assertTrue(0 <= x0 < x1 <= 90)
            self.assertTrue(0 <= y - width / 2 and y + width / 2 <= 70)
            self.assertTrue(bbox[0] <= x0 < x1 <= bbox[2])
            self.assertTrue(bbox[1] <= y-width/2 and y+width/2 <= bbox[3])
            covered[int(y-width/2):int(y+width/2), int(x0):int(x1)] = True
        self.assertTrue(np.all(covered[np.asarray(image)[:, :, 3] > 0]))

    def test_empty_image_and_invalid_brush_are_rejected(self):
        for width in (0, -1, 129, 1.5):
            with self.subTest(width=width), self.assertRaises(ValueError):
                paint_reveal_svg(self.sample(), brush_width=width)
        with self.assertRaises(ValueError):
            paint_reveal_svg(Image.new("RGBA", (10, 10)), brush_width=10)

    def test_source_retains_dark_fills_and_isolated_details_without_magenta_ink(self):
        image = Image.new("RGB", (90, 70), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((12, 10, 65, 58), fill="#f08020", outline="#ff00c8", width=3)
        draw.rectangle((30, 25, 42, 40), fill="#151515")
        draw.rectangle((78, 3, 79, 4), fill="#0088aa")
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        result = prepare_paint_image(stream.getvalue(), ink_mode="magenta")
        self.assertEqual(result.getpixel((0, 0))[3], 0)
        self.assertEqual(result.getpixel((12, 30)), (0, 0, 0, 255))
        self.assertEqual(result.getpixel((33, 30)), (21, 21, 21, 255))
        self.assertEqual(result.getpixel((78, 3)), (0, 136, 170, 255))

    def test_both_layers_share_embedded_image_bounds_and_invisible_anchors(self):
        image = self.sample()
        mask = Image.new("L", image.size, "white")
        ImageDraw.Draw(mask).rectangle((12, 10, 65, 58), outline="black", width=3)
        stroke = b'<svg xmlns="http://www.w3.org/2000/svg" width="90px" height="70px" viewBox="0 0 90 70"><path d="M 12 10 L 65 10" stroke="#000000" stroke-width="3" fill="none"/></svg>'
        outline = ET.fromstring(paint_outline_svg(image, mask, stroke))
        color = ET.fromstring(paint_reveal_svg(image, brush_width=12)[0])
        image_name = "{http://www.w3.org/2000/svg}image"
        for attr in ("x", "y", "width", "height"):
            self.assertEqual(outline.find(image_name).get(attr), color.find(image_name).get(attr))
        def anchors(root):
            return [(p.get("d"), p.get("opacity")) for p in root if p.get("id", "").startswith("paint-anchor-")]
        self.assertEqual(anchors(outline), anchors(color))
        self.assertEqual(len(anchors(outline)), 2)
        for path in outline.findall("{http://www.w3.org/2000/svg}path"):
            self.assertEqual(path.get("opacity"), "0")

    def test_studio_package_uses_the_generated_mask_and_traces(self):
        source = io.BytesIO()
        self.sample().save(source, format="PNG")
        data = source.getvalue()
        result = _convert(data, 90, None, "trace", False, .65, 6, filename="prueba.png")
        mask = base64.b64decode(result["mask_preview_png"])
        strokes = base64.b64decode(result["files"]["trazos.svg"]["data"])
        async def request(stroke_data=strokes):
            return await paint_reveal(UploadFile(filename="prueba.png", file=io.BytesIO(data)),
                UploadFile(filename="mask.png", file=io.BytesIO(mask)),
                UploadFile(filename="strokes.svg", file=io.BytesIO(stroke_data)), 12, "all")
        response = asyncio.run(request())
        with zipfile.ZipFile(io.BytesIO(response.body)) as package:
            self.assertEqual(set(package.namelist()), {"prueba/prueba-linea-guiada.svg", "prueba/prueba-imagen-completa.svg"})
            roots = [ET.fromstring(package.read(name)) for name in package.namelist()]
            self.assertTrue(all(root.get("viewBox") == "0 0 90 70" for root in roots))
            self.assertTrue(all(len([p for p in root if p.get("id", "").startswith("paint-anchor-")]) == 2 for root in roots))
        with self.assertRaises(HTTPException):
            asyncio.run(request(b"<svg><script/></svg>"))


if __name__ == "__main__":
    unittest.main()
