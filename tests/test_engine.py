import importlib
import io
import math
import re
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch

from PIL import Image, ImageDraw


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def blank():
    return Image.new("RGB", (100, 100), "white")


def geometric_preview(result):
    """Polyline/stroke test renderer, not an independent SVG renderer."""
    scale = 4
    image = Image.new("L", (result.width * scale, result.height * scale), 255)
    draw = ImageDraw.Draw(image)
    for stroke in result.strokes:
        points = [(x * scale, y * scale) for x, y in stroke.points]
        width = max(1, round(stroke.width * scale))
        draw.line(points, fill=0, width=width, joint="curve")
        radius = stroke.width * scale / 2
        for x, y in (points[0], points[-1]):
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=0)
    return image.resize((result.width, result.height), Image.Resampling.LANCZOS)


class EngineTests(unittest.TestCase):
    def convert(self, image, **kwargs):
        api = importlib.import_module("svg_generator")
        if not hasattr(api, "convert_image"):
            self.fail("Automatic centerline conversion is not implemented yet")
        return api.convert_image(png(image), api.TraceOptions(**kwargs))

    def test_duplicate_simplified_paths_are_removed_without_losing_distinct_strokes(self):
        from svg_generator.engine import _remove_duplicate_paths
        from svg_generator.models import Stroke
        base = Stroke(((5, 5), (10, 5), (15, 5)), 2, '#000000')
        same_path = Stroke(((5, 5), (8, 5), (12, 5), (15, 5)), 2, '#000000')
        reversed_path = Stroke(tuple(reversed(same_path.points)), 2, '#000000')
        other_width = Stroke(base.points, 3, '#000000')
        other_role = Stroke(base.points, 2, '#000000', outer=True)
        other_shape = Stroke(((5, 5), (10, 10), (15, 5)), 2, '#000000')
        strokes, count = _remove_duplicate_paths(
            [base, same_path, reversed_path, other_width, other_role, other_shape], 40, 40, 3
        )
        self.assertEqual(count, 2)
        self.assertEqual(strokes, [base, other_width, other_role, other_shape])

        image = blank()
        ImageDraw.Draw(image).line((5, 5, 15, 5), fill='black', width=2)
        with patch('svg_generator.engine.extract_strokes', return_value=[base, same_path]):
            result = self.convert(image, simplify_tolerance=3)
        self.assertEqual(result.report['duplicate_paths_removed'], 1)
        self.assertEqual(result.report['path_count'], 1)
        self.assertEqual(len(ET.fromstring(result.svg)), 1)

    def test_single_straight_line_is_one_central_movement(self):
        image = blank()
        ImageDraw.Draw(image).line((10, 50, 90, 50), fill="black", width=5)
        result = self.convert(image)
        self.assertEqual(len(result.strokes), 1)
        stroke = result.strokes[0]
        self.assertLess(abs(stroke.width - 5), 1)
        self.assertLess(abs(stroke.start[1] - 50), 1)
        self.assertLess(abs(stroke.end[1] - 50), 1)
        self.assertGreater(stroke.length, 70)

    def test_two_disconnected_lines_have_no_connector(self):
        image = blank()
        draw = ImageDraw.Draw(image)
        draw.line((10, 20, 35, 20), fill="black", width=3)
        draw.line((65, 80, 90, 80), fill="black", width=3)
        result = self.convert(image)
        self.assertEqual(len(result.strokes), 2)
        self.assertGreater(geometric_preview(result).getpixel((50, 50)), 250)
        for stroke in result.strokes:
            self.assertLess(stroke.length, 40)

    def test_equal_width_crossing_preserves_two_straight_movements(self):
        image = blank()
        draw = ImageDraw.Draw(image)
        draw.line((10, 50, 90, 50), fill="black", width=5)
        draw.line((50, 10, 50, 90), fill="black", width=5)
        result = self.convert(image)
        self.assertEqual(len(result.strokes), 2)
        for stroke in result.strokes:
            x_extent = max(p[0] for p in stroke.points) - min(p[0] for p in stroke.points)
            y_extent = max(p[1] for p in stroke.points) - min(p[1] for p in stroke.points)
            self.assertLess(min(x_extent, y_extent), 2)

    def test_circle_remains_a_closed_movement_with_a_hole(self):
        image = blank()
        ImageDraw.Draw(image).ellipse((20, 20, 80, 80), outline="black", width=5)
        result = self.convert(image)
        self.assertEqual(len(result.strokes), 1)
        self.assertTrue(result.strokes[0].closed)
        self.assertGreater(geometric_preview(result).getpixel((50, 50)), 250)

    def test_small_dot_is_preserved_as_positive_length_geometry(self):
        image = blank()
        ImageDraw.Draw(image).ellipse((49, 49, 51, 51), fill="black")
        result = self.convert(image)
        self.assertTrue(result.strokes)
        self.assertTrue(all(s.length > 0 for s in result.strokes))
        self.assertLess(geometric_preview(result).getpixel((50, 50)), 150)

    def test_off_center_hole_in_a_solid_shape_stays_white(self):
        image = blank()
        draw = ImageDraw.Draw(image)
        draw.ellipse((15, 15, 85, 85), fill="black")
        draw.ellipse((60, 35, 70, 45), fill="white")
        result = self.convert(image)
        self.assertGreater(geometric_preview(result).getpixel((65, 40)), 200)

    def test_curved_line_and_corner_preserve_their_shape(self):
        for points in ([(10, 80), (20, 55), (35, 35), (55, 20), (80, 10)],
                       [(10, 20), (70, 20), (70, 80)]):
            with self.subTest(points=points):
                image = blank()
                ImageDraw.Draw(image).line(points, fill="black", width=5, joint="curve")
                result = self.convert(image)
                self.assertEqual(len(result.strokes), 1)
                rendered = geometric_preview(result)
                for point in points[1:-1]:
                    self.assertLess(rendered.getpixel(point), 150)

    def test_width_change_uses_only_strokes_and_keeps_both_regions(self):
        image = blank()
        draw = ImageDraw.Draw(image)
        draw.line((10, 50, 50, 50), fill="black", width=3)
        draw.line((50, 50, 90, 50), fill="black", width=11)
        result = self.convert(image)
        self.assertLess(min(s.width for s in result.strokes), 5)
        self.assertGreater(max(s.width for s in result.strokes), 8)
        self.assertTrue(all(math.isfinite(s.width) and s.width > 0 for s in result.strokes))

    def test_svg_has_explicit_strokes_and_no_embedded_art(self):
        image = blank()
        ImageDraw.Draw(image).line((10, 50, 90, 50), fill="#183449", width=5)
        result = self.convert(image)
        root = ET.fromstring(result.svg)
        ns = "{http://www.w3.org/2000/svg}"
        self.assertEqual(root.attrib["viewBox"], "0 0 100 100")
        self.assertFalse(list(root.iter(ns + "image")))
        paths = list(root.iter(ns + "path"))
        self.assertEqual(len(paths), 1)
        self.assertEqual(paths[0].attrib["fill"], "none")
        self.assertEqual(paths[0].attrib["stroke"], "#183449")
        self.assertGreater(float(paths[0].attrib["stroke-width"]), 0)

    def test_color_override_does_not_change_centerline_or_estimated_width(self):
        large = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
        ImageDraw.Draw(large).line((40, 200, 360, 200), fill="#183449", width=20)
        image = large.resize((100, 100), Image.Resampling.LANCZOS)
        original = self.convert(image)
        recolored = self.convert(image, stroke_color="#000000")
        self.assertEqual([s.points for s in original.strokes], [s.points for s in recolored.strokes])
        self.assertEqual([s.width for s in original.strokes], [s.width for s in recolored.strokes])

    def test_fixed_width_preserves_a_line_center(self):
        image = blank()
        ImageDraw.Draw(image).line((10, 50, 90, 50), fill="black", width=5)
        original = self.convert(image)
        fixed = self.convert(image, stroke_width=3)
        self.assertEqual(original.strokes[0].points, fixed.strokes[0].points)
        self.assertEqual(fixed.strokes[0].width, 3)

    def test_diagonal_crossing_is_two_continuous_movements(self):
        for width in (2, 3, 4, 5, 7, 9):
            with self.subTest(width=width):
                image = blank()
                draw = ImageDraw.Draw(image)
                draw.line((10, 10, 90, 90), fill="black", width=width)
                draw.line((90, 10, 10, 90), fill="black", width=width)
                result = self.convert(image)
                self.assertEqual(len(result.strokes), 2)
                for stroke in result.strokes:
                    self.assertGreater(math.dist(stroke.start, stroke.end), 90)

    def test_rotated_uniform_line_does_not_fragment_at_caps(self):
        for width in (5, 7):
            with self.subTest(width=width):
                image = blank()
                ImageDraw.Draw(image).line((5, 25, 95, 75), fill="black", width=width)
                self.assertEqual(len(self.convert(image).strokes), 1)

    def test_semitransparent_line_retains_width_and_visible_color(self):
        image = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        ImageDraw.Draw(image).line((10, 50, 90, 50), fill=(0, 0, 0, 100), width=9)
        result = self.convert(image)
        self.assertEqual(len(result.strokes), 1)
        self.assertGreater(result.strokes[0].width, 8)
        self.assertEqual(result.strokes[0].color, "#9b9b9b")

    def test_tiny_positive_width_is_serialized_as_positive(self):
        image = blank()
        ImageDraw.Draw(image).line((10, 50, 90, 50), fill="black", width=3)
        root = ET.fromstring(self.convert(image, stroke_width=0.0001).svg)
        path = root.find("{http://www.w3.org/2000/svg}path")
        self.assertGreater(float(path.attrib["stroke-width"]), 0)
        self.assertAlmostEqual(float(path.attrib["stroke-width"]), 0.0001)

    def test_high_tolerance_does_not_collapse_a_small_loop(self):
        image = blank()
        ImageDraw.Draw(image).ellipse((17, 17, 23, 23), outline="black", width=1)
        root = ET.fromstring(self.convert(image, simplify_tolerance=8).svg)
        for path in root.findall("{http://www.w3.org/2000/svg}path"):
            numbers = list(map(float, re.findall(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?", path.attrib["d"])))
            distinct = set(zip(numbers[::2], numbers[1::2]))
            self.assertGreaterEqual(len(distinct), 3)


if __name__ == "__main__":
    unittest.main()
