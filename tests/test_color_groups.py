"""Regression tests for the opt-in color-group comparison."""
import base64
import asyncio
import io
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image, ImageDraw
import numpy as np
from skimage.measure import points_in_poly

from fastapi import HTTPException, UploadFile
from studio.app import _color_group_variants, _convert, color_groups
from svg_generator import TraceOptions
from svg_generator.color_regions import _color_selection, color_layer
from svg_generator.image import prepare_image


def sample():
    image = Image.new("RGB", (120, 90), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((12, 12, 105, 78), fill="#fe8003", outline="black", width=2)
    for x in range(20, 100, 4):
        draw.rectangle((x, 20, x + 1, 70), fill="#fe8104")
    draw.rectangle((38, 32, 52, 48), fill="#2277cc")
    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


class ColorGroupsTests(unittest.TestCase):
    def test_missing_magenta_explains_the_problem_in_spanish(self):
        upload = UploadFile(filename="sample.png", file=io.BytesIO(sample()))
        with self.assertRaises(HTTPException) as raised:
            asyncio.run(color_groups(upload, False, False, 2, True, "magenta"))
        self.assertEqual(raised.exception.status_code, 422)
        self.assertIn("No se encontró tinta magenta visible", raised.exception.detail)

    @unittest.skipUnless(shutil.which('node'), 'Node.js no está disponible')
    def test_color_editor_interactions(self):
        root = Path(__file__).resolve().parent.parent
        result = subprocess.run(['node', '--test', str(root / 'tests/color_editor.test.cjs')],
                                cwd=root, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_small_near_color_islands_join_neighbors_without_erasing_details(self):
        from svg_generator.color_regions import _merge_nearby_islands
        labels = np.ones((30, 40), dtype=np.uint16)
        visible = np.ones(labels.shape, dtype=bool)
        palette = np.array([[255, 255, 255], [254, 128, 3], [240, 119, 15],
                            [30, 100, 210], [0, 0, 0]], dtype=np.uint8)
        labels[3:5, 4:6] = 2  # subtle orange noise in the orange region
        labels[10:12, 12:14] = 3  # small, intentionally different blue detail
        labels[15:20, 25:30] = 2  # significant separate orange shape
        labels[6:8, 20:22] = 4
        visible[6:8, 20:22] = False  # transparency and ink are not filled
        merged = _merge_nearby_islands(labels, palette, visible, max_pixels=10, max_distance=32)
        self.assertTrue(np.all(merged[3:5, 4:6] == 1))
        self.assertTrue(np.all(merged[10:12, 12:14] == 3))
        self.assertTrue(np.all(merged[15:20, 25:30] == 2))
        np.testing.assert_array_equal(merged[~visible], labels[~visible])
        self.assertTrue(np.all(labels[3:5, 4:6] == 2))

    def test_grouping_merges_similar_colors_without_changing_default(self):
        data = sample()
        prepared = prepare_image(data, TraceOptions())
        selection = _color_selection(prepared, "auto")
        baseline, _ = color_layer(prepared, _selection=selection)
        result = _color_group_variants(data)
        actual = base64.b64decode(result["actual"]).decode()
        simplified = base64.b64decode(result["simplified"]).decode()
        self.assertEqual(actual, baseline)
        original, merged = ET.fromstring(actual), ET.fromstring(simplified)
        self.assertEqual(result["width"], 120)
        self.assertEqual(result["height"], 90)
        self.assertEqual(original.get("viewBox"), merged.get("viewBox"))
        self.assertLess(len(merged), len(original))
        self.assertLess(sum(p.get("d").count("M ") for p in merged),
                        sum(p.get("d").count("M ") for p in original))
        self.assertTrue(any(p.get("fill") == "#2277cc" for p in merged))
        self.assertTrue(all(p.get("stroke") == "none" for p in merged))

    def test_color_adjustments_are_used_in_the_original_comparison(self):
        data = sample()
        prepared = prepare_image(data, TraceOptions())
        expected, _ = color_layer(prepared, fill_under_ink=True, smooth=True)
        result = _color_group_variants(data, fill_under_ink=True, smooth=True)
        self.assertEqual(base64.b64decode(result["actual"]).decode(), expected)

    def test_endpoint_matches_exported_svg_without_mutating_the_archive(self):
        data = sample()
        conversion = _convert(data, 90, None, "trace", False, .65, 6,
                              color_format="both", color_smooth=True, color_fill_under_ink=False)
        before = conversion["zip"]
        upload = UploadFile(filename="sample.png", file=io.BytesIO(data))
        result = asyncio.run(color_groups(upload, False, True, 2, False))
        self.assertEqual(result["actual"], conversion["files"]["color.svg"]["data"])
        self.assertEqual(conversion["zip"], before)
        self.assertEqual(conversion["color_group_options"], {"fill_under_ink": False, "smooth": True, "ink_mode": "all"})

    def test_magenta_generation_and_color_groups_share_ink_selection(self):
        image = Image.new("RGB", (120, 90), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((12, 12, 105, 78), fill="#eeaa55", outline="#ff00c8", width=5)
        draw.rectangle((30, 30, 55, 55), fill="#202020")
        data = io.BytesIO()
        image.save(data, format="PNG")
        raw = data.getvalue()
        conversion = _convert(raw, 90, None, "trace", False, .65, 6,
                              color_format="both", ink_mode="magenta", color_fill_under_ink=False)
        self.assertEqual(conversion["color_group_options"]["ink_mode"], "magenta")
        upload = UploadFile(filename="magenta.png", file=io.BytesIO(raw))
        groups = asyncio.run(color_groups(upload, False, False, 2, False, "magenta"))
        self.assertEqual(groups["actual"], conversion["files"]["color.svg"]["data"])
        with Image.open(io.BytesIO(base64.b64decode(conversion["files"]["color.png"]["data"]))) as color:
            self.assertGreater(color.convert("RGBA").getpixel((40, 40))[3], 0)
            self.assertEqual(color.convert("RGBA").getpixel((14, 14))[3], 0)

    def test_simplified_only_endpoint_avoids_the_unused_actual_variant(self):
        data = sample()
        both = _color_group_variants(data, inset=1, fill_under_ink=False)
        upload = UploadFile(filename="sample.png", file=io.BytesIO(data))
        edited = asyncio.run(color_groups(upload, False, False, 1, True))
        self.assertNotIn("actual", edited)
        self.assertEqual(edited["simplified"], both["simplified"])
        self.assertEqual((edited["width"], edited["height"]), (120, 90))

    def test_simplified_svg_keeps_ink_transparent_for_color_drawn_after_strokes(self):
        image = Image.new("RGB", (100, 80), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((12, 10, 86, 69), fill="#ee8800", outline="black", width=6)
        draw.rectangle((46, 16, 80, 63), fill="#2277cc")
        draw.line((45, 20, 45, 60), fill="black", width=6)
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        without = _color_group_variants(stream.getvalue(), fill_under_ink=False)
        with_ink = _color_group_variants(stream.getvalue(), fill_under_ink=True)
        self.assertNotEqual(without["simplified"], with_ink["simplified"])

        def contains(encoded, x, y):
            root = ET.fromstring(base64.b64decode(encoded))
            for path in root:
                inside = False
                for part in path.get("d").split("M ")[1:]:
                    values = list(map(float, re.findall(r"-?\d+(?:\.\d+)?", part)))
                    vertices = np.asarray(list(zip(values[::2], values[1::2])))
                    if len(vertices) >= 3 and points_in_poly(np.array([[x, y]]), vertices)[0]:
                        inside = not inside
                if inside:
                    return True
            return False

        self.assertFalse(contains(without["simplified"], 45, 35))
        self.assertTrue(contains(with_ink["simplified"], 45, 35))
        for result in (without, with_ink):
            self.assertFalse(contains(result["simplified"], 13, 35))
            self.assertFalse(contains(result["simplified"], 5, 35))
            self.assertTrue(contains(result["simplified"], 30, 35))
            self.assertTrue(contains(result["simplified"], 60, 35))

    def test_inset_retracts_color_without_scaling_or_splitting_touching_colors(self):
        image = Image.new("RGB", (100, 80), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((12, 10, 86, 69), fill="#ee8800", outline="black", width=6)
        draw.rectangle((46, 16, 80, 63), fill="#2277cc")
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        no_inset = _color_group_variants(stream.getvalue(), inset=0, fill_under_ink=False)
        inset = _color_group_variants(stream.getvalue(), inset=2, fill_under_ink=False)
        self.assertEqual(_color_group_variants(stream.getvalue(), fill_under_ink=False)["simplified"], no_inset["simplified"])
        self.assertEqual(no_inset["actual"], inset["actual"])

        def contains(encoded, x, y):
            root = ET.fromstring(base64.b64decode(encoded))
            self.assertEqual(root.get("viewBox"), "0 0 100 80")
            self.assertEqual((root.get("width"), root.get("height")), ("100px", "80px"))
            for path in root:
                inside = False
                for part in path.get("d").split("M ")[1:]:
                    values = list(map(float, re.findall(r"-?\d+(?:\.\d+)?", part)))
                    vertices = np.asarray(list(zip(values[::2], values[1::2])))
                    if len(vertices) >= 3 and points_in_poly(np.array([[x, y]]), vertices)[0]:
                        inside = not inside
                if inside:
                    return True
            return False

        self.assertTrue(contains(no_inset["simplified"], 18, 35))
        self.assertFalse(contains(inset["simplified"], 18, 35))
        self.assertTrue(contains(inset["simplified"], 21, 35))
        self.assertTrue(contains(inset["simplified"], 45, 35))
        self.assertTrue(contains(inset["simplified"], 46, 35))

    def test_color_inset_rejects_unsupported_values(self):
        for value in (-1, 4, 1.5, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                _color_group_variants(sample(), inset=value)

    def test_simplified_color_and_strokes_share_original_canvas(self):
        source = Image.open(io.BytesIO(sample()))
        landscape = io.BytesIO()
        source.save(landscape, format="PNG")
        portrait = io.BytesIO()
        source.transpose(Image.Transpose.ROTATE_90).save(portrait, format="PNG")
        # JPEG orientation is applied during preparation, before either export.
        oriented = io.BytesIO()
        exif = Image.Exif()
        exif[274] = 6
        source.save(oriented, format="JPEG", exif=exif)
        for data, width, height in ((landscape.getvalue(), 120, 90),
                                    (portrait.getvalue(), 90, 120),
                                    (oriented.getvalue(), 90, 120)):
            with self.subTest(width=width, height=height, jpeg=data.startswith(b"\xff\xd8")):
                conversion = _convert(data, 90, None, "trace", False, .65, 6)
                variants = _color_group_variants(data)
                strokes = ET.fromstring(base64.b64decode(conversion["files"]["trazos.svg"]["data"]))
                simplified = ET.fromstring(base64.b64decode(variants["simplified"]))
                expected = {"width": f"{width}px", "height": f"{height}px",
                            "viewBox": f"0 0 {width} {height}"}
                for root in (strokes, simplified):
                    self.assertEqual({key: root.get(key) for key in expected}, expected)


if __name__ == "__main__":
    unittest.main()
