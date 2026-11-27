"""Observable contracts for optional, independent geometric shadows."""

from dataclasses import replace
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw

from svg_generator import TraceOptions, convert_image
from svg_generator.shadows import generate_shadows


def image_bytes(image):
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def circle(size=200):
    image = Image.new("RGB", (size, size), "white")
    margin = size // 10
    ImageDraw.Draw(image).ellipse((margin, margin, size-margin, size-margin),
                                 outline="black", width=max(2, size//50))
    return image


class ShadowTests(unittest.TestCase):
    def test_shadow_png_is_transparent_and_preserves_hatch_geometry(self):
        data = image_bytes(circle())
        vector = convert_image(data, TraceOptions(shadows_only=True, shadow_color="#456789"))
        raster = convert_image(data, TraceOptions(shadows_only=True, shadow_color="#456789", shadow_format="png"))
        self.assertEqual(raster.strokes, vector.strokes)
        self.assertEqual(raster.svg, "")
        self.assertEqual(raster.report["png_sha256"], hashlib.sha256(raster.png).hexdigest())
        self.assertNotIn("svg_sha256", raster.report)
        with Image.open(io.BytesIO(raster.png)) as image:
            self.assertEqual(image.size, (200, 200))
            self.assertEqual(image.mode, "RGBA")
            self.assertEqual(image.getpixel((0, 0))[3], 0)
            rgba = np.asarray(image)
            self.assertGreater(np.count_nonzero(rgba[..., 3]), 0)
            self.assertTrue(np.all(rgba[rgba[..., 3] > 0, :3] == [69, 103, 137]))

    def test_empty_shadow_png_is_transparent(self):
        result = convert_image(image_bytes(circle()), TraceOptions(shadows_only=True, shadow_strength=0, shadow_format="png"))
        with Image.open(io.BytesIO(result.png)) as image:
            self.assertIsNone(image.getchannel("A").getbbox())
        self.assertEqual(result.report["shadow_path_count"], 0)

    def test_cli_infers_shadow_png_and_rejects_drawing_png(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, destination, report = root/"input.png", root/"output.png", root/"report.json"
            source.write_bytes(image_bytes(circle()))
            command = [sys.executable, "-m", "svg_generator", str(source), "-o", str(destination),
                       "--report", str(report), "--shadows-only"]
            completed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            with Image.open(destination) as image:
                self.assertEqual(image.size, (200, 200))
                self.assertIsNotNone(image.getchannel("A").getbbox())
            stats = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(stats["options"]["shadow_format"], "png")
            self.assertEqual(stats["png_sha256"], hashlib.sha256(destination.read_bytes()).hexdigest())
            failed = subprocess.run([sys.executable, "-m", "svg_generator", str(source), "-o", str(destination)],
                                    capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)

    def test_shadows_only_exports_exact_shadow_layer_without_drawing(self):
        data = image_bytes(circle())
        combined = convert_image(data, TraceOptions(shadows=True))
        only = convert_image(data, TraceOptions(shadows_only=True))
        self.assertTrue(only.strokes)
        self.assertEqual(only.strokes, combined.shadow_strokes)
        self.assertEqual(only.strokes, only.shadow_strokes)
        self.assertEqual((only.width, only.height), (200, 200))
        self.assertEqual(only.report["drawing_path_count"], 0)
        self.assertEqual(only.report["path_count"], len(only.shadow_strokes))
        self.assertEqual(only.report["output_mode"], "shadows_only")
        actual = list(ET.fromstring(only.svg))
        expected = [p for p in ET.fromstring(combined.svg) if p.attrib["id"].startswith("shadow-")]
        self.assertEqual([p.attrib for p in actual], [p.attrib for p in expected])
        self.assertTrue(all(p.tag.endswith("path") and p.attrib["fill"] == "none" for p in actual))
        self.assertEqual(only.svg, convert_image(data, TraceOptions(shadows=True, shadows_only=True)).svg)

    def test_shadows_only_ignores_contour_styling_and_preserves_custom_shadow_controls(self):
        data = image_bytes(circle())
        options = TraceOptions(shadows_only=True, shadow_color="#456789", shadow_light_angle=0)
        original = convert_image(data, options)
        # A contour wider than the canvas must not fail an export without contours.
        changed = convert_image(data, replace(options, stroke_color="#ff0000", stroke_width=1000))
        self.assertEqual(changed.svg, original.svg)
        self.assertEqual({s.color for s in changed.strokes}, {"#456789"})

    def test_shadows_only_with_no_shadow_area_exports_empty_svg_without_contours(self):
        image = Image.new("RGB", (200, 200), "white")
        ImageDraw.Draw(image).line((10, 100, 190, 100), fill="black", width=3)
        for data, options in (
            (image_bytes(image), TraceOptions(shadows_only=True)),
            (image_bytes(circle()), TraceOptions(shadows_only=True, shadow_strength=0)),
        ):
            with self.subTest(options=options):
                result = convert_image(data, options)
                self.assertEqual(list(ET.fromstring(result.svg)), [])
                self.assertEqual(result.strokes, ())
                self.assertEqual(result.report["drawing_path_count"], 0)
                self.assertEqual(result.report["shadow_path_count"], 0)
                self.assertEqual(result.report["total_pen_up_distance"], 0)

    def test_cli_shadows_only_works_without_shadows_flag(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, destination, report = root/"input.png", root/"output.svg", root/"report.json"
            source.write_bytes(image_bytes(circle()))
            command = [sys.executable, "-m", "svg_generator", str(source), "-o", str(destination),
                       "--report", str(report), "--shadows-only", "--shadow-color", "#abcdef"]
            completed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            paths = list(ET.fromstring(destination.read_text(encoding="utf-8")))
            self.assertTrue(paths)
            self.assertTrue(all(p.attrib["id"].startswith("shadow-") for p in paths))
            self.assertEqual({p.attrib["stroke"] for p in paths}, {"#abcdef"})
            stats = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(stats["drawing_path_count"], 0)
            self.assertEqual(stats["shadow_path_count"], len(paths))

    def test_cli_generates_independent_shadow_paths_and_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, destination, report = root/"input.png", root/"output.svg", root/"report.json"
            source.write_bytes(image_bytes(circle()))
            command = [sys.executable, "-m", "svg_generator", str(source), "-o", str(destination),
                       "--report", str(report), "--shadows", "--shadow-light-angle", "180",
                       "--shadow-color", "#9bb5c4", "--shadow-spacing", "5"]
            completed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            paths = list(ET.fromstring(destination.read_text(encoding="utf-8")))
            shadows = [p for p in paths if p.attrib["id"].startswith("shadow-")]
            self.assertTrue(shadows)
            self.assertEqual({p.attrib["stroke"] for p in shadows}, {"#9bb5c4"})
            self.assertEqual(json.loads(report.read_text(encoding="utf-8"))["shadow_path_count"], len(shadows))
            original_output = destination.read_bytes()
            failed = subprocess.run(command + ["--shadow-strength", "2"], capture_output=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertEqual(destination.read_bytes(), original_output)

    def test_disabled_preserves_preexisting_reference_svg_bytes(self):
        data = Path("tests/fixtures/unicorn.png").read_bytes()
        result = convert_image(data, TraceOptions(shadows=False))
        self.assertEqual(hashlib.sha256(result.svg.encode()).hexdigest(),
                         "2a11b6c9ac3be4fb6d16007e0ab5c9ac095cab53ef100ebed189002c576f1985")

    def test_enabled_appends_shadows_without_changing_drawing_paths(self):
        data = image_bytes(circle())
        base = convert_image(data)
        shaded = convert_image(data, TraceOptions(shadows=True))
        self.assertGreater(len(shaded.shadow_strokes), 5)
        self.assertEqual(shaded.strokes[:len(base.strokes)], base.strokes)
        self.assertEqual(shaded.strokes[len(base.strokes):], shaded.shadow_strokes)
        base_paths = list(ET.fromstring(base.svg))
        shaded_paths = list(ET.fromstring(shaded.svg))
        self.assertEqual([p.attrib for p in shaded_paths[:len(base_paths)]],
                         [p.attrib for p in base_paths])
        for path in shaded_paths[len(base_paths):]:
            self.assertTrue(path.attrib["id"].startswith("shadow-"))
            self.assertEqual(path.attrib["fill"], "none")
            self.assertGreater(float(path.attrib["stroke-width"]), 0)
            self.assertEqual(path.attrib["d"].count("M"), 1)
        self.assertEqual(shaded.report["shadow_path_count"], len(shaded.shadow_strokes))

    def test_light_reverses_shadow_side_and_repeated_output_is_exact(self):
        data = image_bytes(circle())
        left_light = convert_image(data, TraceOptions(shadows=True, shadow_light_angle=180))
        right_light = convert_image(data, TraceOptions(shadows=True, shadow_light_angle=0))
        def shadow_x(result):
            return sum((s.start[0]+s.end[0])/2*s.length for s in result.shadow_strokes) / sum(s.length for s in result.shadow_strokes)
        self.assertGreater(shadow_x(left_light), 115)
        self.assertLess(shadow_x(right_light), 85)
        again = convert_image(data, TraceOptions(shadows=True, shadow_light_angle=180))
        self.assertEqual(left_light.svg, again.svg)
        self.assertEqual(left_light.strokes, again.strokes)

    def test_reference_style_uses_fine_dark_hatching_and_leaves_lit_core_white(self):
        result = convert_image(image_bytes(circle()), TraceOptions(shadows=True))
        self.assertTrue(result.shadow_strokes)
        for stroke in result.shadow_strokes:
            channels = [int(stroke.color[i:i+2], 16) for i in (1,3,5)]
            self.assertLessEqual(max(channels), 80)
            self.assertLess(stroke.width, 2)
            dx, dy = stroke.end[0]-stroke.start[0], stroke.end[1]-stroke.start[1]
            self.assertLess(dx * dy, 0)
            for x, y in stroke.points:
                self.assertGreater(math.dist((100,100),(x,y)), 30)

    def test_full_hatch_segments_remain_inside_and_avoid_internal_ink(self):
        image = circle()
        ImageDraw.Draw(image).line((65, 100, 130, 100), fill="black", width=5)
        result = convert_image(image_bytes(image), TraceOptions(shadows=True))
        source = np.asarray(image.convert("L"))
        self.assertTrue(result.shadow_strokes)
        for stroke in result.shadow_strokes:
            self.assertEqual(len(stroke.points), 2)
            radius = math.ceil(stroke.width/2)
            for t in np.linspace(0, 1, max(3, math.ceil(stroke.length*2))):
                x, y = [round(a+(b-a)*t) for a,b in zip(stroke.start, stroke.end)]
                self.assertGreater(x, 21+radius)
                self.assertLess(x, 179-radius)
                self.assertGreater(y, 21+radius)
                self.assertLess(y, 179-radius)
                self.assertTrue((source[y-radius:y+radius+1, x-radius:x+radius+1] > 200).all())

    def test_open_line_and_tiny_interior_have_no_invented_background_shadow(self):
        image = Image.new("RGB", (200,200), "white")
        draw = ImageDraw.Draw(image)
        draw.line((10,60,190,60), fill="black", width=3)
        draw.ellipse((60,120,66,126), outline="black", width=2)
        result = convert_image(image_bytes(image), TraceOptions(shadows=True))
        self.assertEqual(result.shadow_strokes, ())
        self.assertTrue(any("region" in warning.lower() for warning in result.warnings))

    def test_shadow_geometry_independent_of_drawing_color_and_width(self):
        data = image_bytes(circle())
        options = TraceOptions(shadows=True)
        base = convert_image(data, options)
        changed = convert_image(data, replace(options, stroke_color="#cc0000", stroke_width=7))
        self.assertEqual(base.shadow_strokes, changed.shadow_strokes)
        zero = convert_image(data, replace(options, shadow_strength=0))
        self.assertEqual(zero.shadow_strokes, ())

    def test_invalid_options_rejected_before_conversion(self):
        for kwargs in ({"shadows": "yes"}, {"shadows_only": "yes"}, {"shadows_only": 1}, {"shadow_color": "red"},
                       {"shadow_spacing": 0}, {"shadow_spacing": float("nan")},
                       {"shadow_strength": -0.1}, {"shadow_strength": 1.1},
                       {"shadow_light_angle": float("inf")},
                       {"shadow_light_elevation": 0}, {"shadow_light_elevation": 91}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                TraceOptions(**kwargs)

    def test_large_analysis_is_bounded_and_output_is_in_source_coordinates(self):
        result = convert_image(image_bytes(circle(1400)), TraceOptions(shadows=True))
        self.assertTrue(result.shadow_strokes)
        self.assertLessEqual(max(result.report["shadows"]["analysis_size"]), 1024)
        self.assertLessEqual(len(result.shadow_strokes), 12000)
        self.assertGreater(max(p[0] for s in result.shadow_strokes for p in s.points), 1100)

    def test_reduced_analysis_keeps_a_single_source_pixel_as_a_clipping_barrier(self):
        mask = np.zeros((576,24576), dtype=bool)
        mask[32:36,32:544] = mask[540:544,32:544] = True
        mask[32:544,32:36] = mask[32:544,540:544] = True
        prepared = SimpleNamespace(width=24576,height=576,mask=mask)
        options = TraceOptions(shadows=True)
        pixel = (387,383)
        def hits_pixel(stroke):
            a, b = np.array(stroke.start), np.array(stroke.end)
            t = np.clip(np.dot(np.array(pixel)-a,b-a)/np.dot(b-a,b-a),0,1)
            return np.linalg.norm(np.array(pixel)-(a+t*(b-a))) <= stroke.width/2
        before = generate_shadows(prepared,options)
        self.assertTrue(any(hits_pixel(s) for s in before.strokes))
        mask[pixel[1],pixel[0]] = True
        after = generate_shadows(prepared,options)
        self.assertFalse(any(hits_pixel(s) for s in after.strokes))

    def test_report_compares_drawing_travel_and_separates_total_shadow_travel(self):
        data = image_bytes(circle())
        base = convert_image(data)
        shaded = convert_image(data,TraceOptions(shadows=True))
        self.assertEqual(shaded.report["pen_up_distance"],base.report["pen_up_distance"])
        self.assertEqual(shaded.report["baseline_pen_up_distance"],base.report["baseline_pen_up_distance"])
        total = sum(math.dist(a.end,b.start) for a,b in zip(shaded.strokes,shaded.strokes[1:]))
        self.assertAlmostEqual(shaded.report["total_pen_up_distance"],total,places=3)
        self.assertGreater(total,0)

    def test_tightly_cropped_closed_shape_is_shaded_but_open_shape_is_not(self):
        for shape in ("ellipse","rectangle"):
            with self.subTest(shape=shape):
                image = Image.new("L",(200,200),255)
                getattr(ImageDraw.Draw(image),shape)((0,0,199,199),outline=0,width=1)
                prepared = SimpleNamespace(width=200,height=200,mask=np.asarray(image)<128)
                self.assertGreater(len(generate_shadows(prepared,TraceOptions(shadows=True)).strokes),5)
        image = Image.new("L",(200,200),255)
        ImageDraw.Draw(image).line([(0,0),(0,199),(199,199),(199,0)],fill=0,width=1)
        prepared = SimpleNamespace(width=200,height=200,mask=np.asarray(image)<128)
        self.assertEqual(generate_shadows(prepared,TraceOptions(shadows=True)).strokes,())


if __name__ == "__main__":
    unittest.main()
