import io
import unittest
from collections import Counter
from xml.etree import ElementTree

import numpy as np
from PIL import Image, ImageDraw

from svg_generator import Stroke, TraceOptions, convert_image
from svg_generator.outline import _coalesce_short_runs, style_outer_strokes


class OuterStrokeTests(unittest.TestCase):
    def test_short_classification_flips_are_merged_without_dropping_long_details(self):
        selected = np.array([False] * 8 + [True] * 3 + [False] * 8 + [True] * 12 + [False] * 8)
        points = tuple((float(x), 0.0) for x in range(len(selected)))
        result = _coalesce_short_runs(selected, points, 4)
        self.assertFalse(result[8:11].any())
        self.assertTrue(result[19:31].all())
        self.assertEqual(len(result), len(selected))

    def test_external_and_internal_runs_preserve_original_edges(self):
        image = Image.new("1", (120, 120), 0)
        ImageDraw.Draw(image).rectangle((15, 15, 105, 105), outline=1, width=3)
        mask = np.asarray(image, dtype=bool)
        strokes = [
            Stroke(tuple((float(x), 16.0) for x in range(16, 105)), 2, "#000000"),
            Stroke(tuple((float(x), 60.0) for x in range(16, 95)), 2, "#000000"),
        ]
        result, report = style_outer_strokes(strokes, mask, 8)
        self.assertEqual(report["status"], "estimated")
        self.assertGreater(report["outer_segments"], 0)
        self.assertTrue(any(s.width == 8 for s in result))
        self.assertTrue(any(s.width == 2 for s in result))
        edges = lambda items: Counter((a, b) for s in items for a, b in zip(s.points, s.points[1:]))
        self.assertEqual(edges(strokes), edges(result))

    def test_unclosed_line_falls_back_without_changing_width(self):
        mask = np.zeros((100, 100), dtype=bool)
        mask[50, 10:90] = True
        stroke = Stroke(((10.5, 50.5), (89.5, 50.5)), 2, "#000000")
        result, report = style_outer_strokes([stroke], mask, 8)
        self.assertEqual(result, [stroke])
        self.assertEqual(report["status"], "undetected")

    def test_opt_in_svg_and_validation(self):
        image = Image.new("RGB", (120, 120), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((15, 15, 105, 105), outline="black", width=3)
        draw.line((30, 60, 90, 60), fill="black", width=3)
        data = io.BytesIO()
        image.save(data, format="PNG")
        result = convert_image(data.getvalue(), TraceOptions(threshold=55, stroke_width=2, outer_stroke_width=8))
        paths = list(ElementTree.fromstring(result.svg))
        self.assertTrue(any(p.get("stroke-width") == "8" for p in paths))
        self.assertTrue(any(p.get("stroke-width") == "2" for p in paths))
        self.assertTrue(all(p.get("fill") == "none" for p in paths))
        with self.assertRaises(ValueError):
            TraceOptions(outer_stroke_width=0)
        with self.assertRaises(ValueError):
            TraceOptions(layer="colors", outer_stroke_width=8)
