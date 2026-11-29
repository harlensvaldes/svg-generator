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
        directions = set()
        for guide in guides:
            self.assertEqual(guide.get("opacity"), "0")
            self.assertEqual(guide.get("stroke-linecap"), "butt")
            parts = guide.get("d").split()
            self.assertEqual((parts[0], parts[3]), ("M", "L"))
            x0, y0, x1, y1 = map(float, (parts[1], parts[2], parts[4], parts[5]))
            width = float(guide.get("stroke-width"))
            if y0 == y1:
                directions.add("right" if x1 > x0 else "left")
                xlo, xhi = sorted((x0, x1))
                self.assertTrue(bbox[0] <= xlo < xhi <= bbox[2])
                self.assertTrue(bbox[1] <= y0-width/2 and y0+width/2 <= bbox[3])
                covered[int(y0-width/2):int(y0+width/2), int(xlo):int(xhi)] = True
            else:
                self.assertEqual(x0, x1)
                directions.add("down" if y1 > y0 else "up")
                ylo, yhi = sorted((y0, y1))
                self.assertTrue(bbox[1] <= ylo < yhi <= bbox[3])
                self.assertTrue(bbox[0] <= x0-width/2 and x0+width/2 <= bbox[2])
                covered[int(ylo):int(yhi), int(x0-width/2):int(x0+width/2)] = True
        self.assertTrue(np.all(covered[np.asarray(image)[:, :, 3] > 0]))
        self.assertEqual(directions, {"left", "right", "up", "down"})
        self.assertEqual(svg, paint_reveal_svg(image, brush_width=12)[0])

    def test_brush_sizes_cover_sparse_pixels_at_edges(self):
        image = Image.new("RGBA", (137, 101))
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, 136, 2), fill="red")
        draw.ellipse((17, 20, 93, 85), fill="blue")
        draw.point((136, 100), fill="green")
        visible = np.asarray(image)[:, :, 3] > 0
        for brush in (1, 12, 24, 48, 64, 128):
            with self.subTest(brush=brush):
                svg, _ = paint_reveal_svg(image, brush_width=brush)
                covered = np.zeros(visible.shape, bool)
                for path in ET.fromstring(svg).findall("{http://www.w3.org/2000/svg}path"):
                    if not path.get("id", "").startswith("paint-guide-"):
                        continue
                    d = path.get("d").split()
                    x0, y0, x1, y1 = map(float, (d[1], d[2], d[4], d[5]))
                    half = float(path.get("stroke-width")) / 2
                    if y0 == y1:
                        xlo, xhi = sorted((x0, x1))
                        covered[int(y0-half):int(y0+half), int(xlo):int(xhi)] = True
                    else:
                        self.assertEqual(x0, x1)
                        ylo, yhi = sorted((y0, y1))
                        covered[int(ylo):int(yhi), int(x0-half):int(x0+half)] = True
                self.assertTrue(np.all(covered[visible]))

    def test_empty_image_and_invalid_brush_are_rejected(self):
        for width in (0, -1, 129, 1.5):
            with self.subTest(width=width), self.assertRaises(ValueError):
                paint_reveal_svg(self.sample(), brush_width=width)
        with self.assertRaises(ValueError):
            paint_reveal_svg(Image.new("RGBA", (10, 10)), brush_width=10)

    def test_color_layer_removes_antialiased_fringe_next_to_ink(self):
        image = Image.new("RGBA", (25, 15), "#f08020")
        draw = ImageDraw.Draw(image)
        draw.line((5, 0, 5, 14), fill="black")
        draw.line((6, 0, 6, 14), fill="#9a8d80")
        draw.line((7, 0, 7, 14), fill="#c4b3a0")
        draw.rectangle((8, 4, 15, 10), fill="#151515")
        mask = Image.new("L", image.size, "white")
        ImageDraw.Draw(mask).line((5, 0, 5, 14), fill="black")
        root = ET.fromstring(paint_reveal_svg(image, ink_mask=mask, brush_width=12)[0])
        picture = root.find("{http://www.w3.org/2000/svg}image")
        href = picture.get("{http://www.w3.org/1999/xlink}href")
        color = Image.open(io.BytesIO(base64.b64decode(href.split(",", 1)[1]))).convert("RGBA")
        for x in (5, 6, 7):
            self.assertEqual(color.getpixel((x, 7))[3], 0)
        self.assertEqual(color.getpixel((8, 7)), (21, 21, 21, 255))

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
            self.assertEqual(set(package.namelist()), {"prueba/prueba-linea-guiada.svg", "prueba/prueba-color-guiado.svg"})
            roots = [ET.fromstring(package.read(name)) for name in package.namelist()]
            self.assertTrue(all(root.get("viewBox") == "0 0 90 70" for root in roots))
            self.assertTrue(all(len([p for p in root if p.get("id", "").startswith("paint-anchor-")]) == 2 for root in roots))
            pictures = [root.find("{http://www.w3.org/2000/svg}image") for root in roots]
            for attr in ("x", "y", "width", "height"):
                self.assertEqual(pictures[0].get(attr), pictures[1].get(attr))
            def pixels(picture):
                href = picture.get("{http://www.w3.org/1999/xlink}href")
                return Image.open(io.BytesIO(base64.b64decode(href.split(",", 1)[1]))).convert("RGBA")
            outline, color = map(pixels, pictures)
            x = 12 - int(pictures[0].get("x"))
            y = 10 - int(pictures[0].get("y"))
            self.assertGreater(outline.getpixel((x, y))[3], 0)
            self.assertEqual(color.getpixel((x, y))[3], 0)
            self.assertEqual(color.getpixel((18-int(pictures[1].get("x")), 18-int(pictures[1].get("y")))), (240, 128, 32, 255))
        with self.assertRaises(HTTPException):
            asyncio.run(request(b"<svg><script/></svg>"))

    def test_dark_color_is_preserved_when_only_magenta_is_ink(self):
        image = Image.new("RGB", (90, 70), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((12, 10, 65, 58), fill="#f08020", outline="#ff00c8", width=3)
        draw.rectangle((30, 25, 42, 40), fill="#151515")
        source = io.BytesIO()
        image.save(source, format="PNG")
        data = source.getvalue()
        result = _convert(data, 90, None, "trace", False, .65, 6, filename="prueba.png", ink_mode="magenta")
        async def request():
            return await paint_reveal(UploadFile(filename="prueba.png", file=io.BytesIO(data)),
                UploadFile(filename="mask.png", file=io.BytesIO(base64.b64decode(result["mask_preview_png"]))),
                UploadFile(filename="strokes.svg", file=io.BytesIO(base64.b64decode(result["files"]["trazos.svg"]["data"]))), 12, "magenta")
        response = asyncio.run(request())
        with zipfile.ZipFile(io.BytesIO(response.body)) as package:
            root = ET.fromstring(package.read("prueba/prueba-color-guiado.svg"))
            picture = root.find("{http://www.w3.org/2000/svg}image")
            href = picture.get("{http://www.w3.org/1999/xlink}href")
            color = Image.open(io.BytesIO(base64.b64decode(href.split(",", 1)[1]))).convert("RGBA")
            x, y = int(picture.get("x")), int(picture.get("y"))
            self.assertEqual(color.getpixel((12-x, 30-y))[3], 0)
            self.assertEqual(color.getpixel((33-x, 30-y)), (21, 21, 21, 255))

    def test_edited_color_keeps_canvas_bounds_and_does_not_overpaint_ink(self):
        original = self.sample()
        source = io.BytesIO()
        original.save(source, format="PNG")
        data = source.getvalue()
        result = _convert(data, 90, None, "trace", False, .65, 6, filename="prueba.png")
        mask_data = base64.b64decode(result["mask_preview_png"])
        stroke_data = base64.b64decode(result["files"]["trazos.svg"]["data"])
        edited = Image.new("RGBA", original.size)
        draw = ImageDraw.Draw(edited)
        # Simulate a simplified polygon already inset from the detected ink.
        draw.rectangle((17, 15, 60, 54), fill="#11aa55")
        draw.rectangle((78, 3, 79, 4), fill="#0088aa")
        encoded = io.BytesIO()
        edited.save(encoded, format="PNG")

        async def request(color_bytes):
            return await paint_reveal(UploadFile(filename="prueba.png", file=io.BytesIO(data)),
                UploadFile(filename="mask.png", file=io.BytesIO(mask_data)),
                UploadFile(filename="strokes.svg", file=io.BytesIO(stroke_data)), 12, "all",
                UploadFile(filename="editado.png", file=io.BytesIO(color_bytes)))

        response = asyncio.run(request(encoded.getvalue()))
        with zipfile.ZipFile(io.BytesIO(response.body)) as package:
            outline = ET.fromstring(package.read("prueba/prueba-linea-guiada.svg"))
            color = ET.fromstring(package.read("prueba/prueba-color-guiado.svg"))
            self.assertEqual(outline.get("viewBox"), color.get("viewBox"))
            image_tag = "{http://www.w3.org/2000/svg}image"
            line_picture, color_picture = outline.find(image_tag), color.find(image_tag)
            for attr in ("x", "y", "width", "height"):
                self.assertEqual(line_picture.get(attr), color_picture.get(attr))
            href = color_picture.get("{http://www.w3.org/1999/xlink}href")
            picture = Image.open(io.BytesIO(base64.b64decode(href.split(",", 1)[1]))).convert("RGBA")
            x, y = int(color_picture.get("x")), int(color_picture.get("y"))
            self.assertEqual(picture.getpixel((17-x, 18-y)), (17, 170, 85, 255))
            self.assertEqual(picture.getpixel((12-x, 18-y))[3], 0)
            self.assertEqual(picture.getpixel((78-x, 3-y)), (0, 136, 170, 255))

        wrong_size = io.BytesIO()
        Image.new("RGBA", (10, 10), "red").save(wrong_size, format="PNG")
        with self.assertRaises(HTTPException):
            asyncio.run(request(wrong_size.getvalue()))


if __name__ == "__main__":
    unittest.main()
