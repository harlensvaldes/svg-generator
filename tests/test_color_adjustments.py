"""Targeted checks for optional color reconstruction and smoothing."""
import io
import unittest

import numpy as np
from PIL import Image, ImageDraw

from svg_generator import TraceOptions, convert_image
from svg_generator.color_regions import _adjust_selection
from svg_generator.image import prepare_image


class ColorAdjustmentTests(unittest.TestCase):
    def image(self):
        image = Image.new("RGB", (120, 100), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((15, 15, 105, 85), fill="#d6a070", outline="black", width=3)
        draw.line((30, 50, 90, 50), fill="black", width=3)
        output = io.BytesIO()
        image.save(output, format="PNG")
        return output.getvalue()

    def test_interior_ink_is_filled_without_coloring_background(self):
        data = self.image()
        plain = convert_image(data, TraceOptions(layer="colors", color_format="png", color_fill_under_ink=False))
        filled = convert_image(data, TraceOptions(layer="colors", color_format="png", color_fill_under_ink=True))
        a = np.asarray(Image.open(io.BytesIO(plain.png)).convert("RGBA"))
        b = np.asarray(Image.open(io.BytesIO(filled.png)).convert("RGBA"))
        self.assertEqual(a[50, 60, 3], 0)
        self.assertGreater(b[50, 60, 3], 0)
        self.assertEqual(b[0, 0, 3], 0)
        self.assertGreater(filled.report["colors"]["filled_under_ink_pixels"], 0)
        svg = convert_image(data, TraceOptions(layer="colors", color_format="svg", color_fill_under_ink=True))
        self.assertEqual(svg.report["colors"]["filled_under_ink_pixels"], filled.report["colors"]["filled_under_ink_pixels"])

    def test_smoothing_preserves_strong_edges_and_transparency(self):
        prepared = prepare_image(self.image(), TraceOptions())
        rgb = prepared.rgb.copy()
        rgb[40, 45] = (200, 145, 100)
        from dataclasses import replace
        prepared = replace(prepared, rgb=rgb)
        foreground = np.zeros(rgb.shape[:2], bool)
        foreground[15:86, 15:106] = True
        ink = np.zeros_like(foreground)
        selection = (foreground, ink, {"status": "detected"}, np.zeros_like(ink), None)
        adjusted, metrics = _adjust_selection(prepared, selection, False, True)
        self.assertEqual(tuple(adjusted[4][40, 45]), tuple(rgb[40, 46]))
        self.assertFalse(adjusted[0][0, 0])
        self.assertGreater(metrics["smoothed_pixels"], 0)

    def test_fill_samples_interior_color_instead_of_dark_antialiasing(self):
        from dataclasses import replace
        prepared = prepare_image(self.image(), TraceOptions())
        rgb = np.empty_like(prepared.rgb)
        rgb[:] = (255, 150, 10)
        rgb[:, 47:53] = (55, 35, 5)  # dark fringe adjacent to the ink
        rgb[:, 49:51] = (0, 0, 0)
        ink = np.zeros(rgb.shape[:2], bool)
        ink[:, 49:51] = True
        foreground = np.ones_like(ink)
        prepared = replace(prepared, rgb=rgb)
        selection = (foreground, ink, {"status": "detected"}, np.zeros_like(ink), None)
        adjusted, metrics = _adjust_selection(prepared, selection, True, False)
        self.assertEqual(tuple(adjusted[4][50, 50]), (255, 150, 10))
        self.assertFalse(adjusted[1][50, 50])
        self.assertGreater(metrics["filled_under_ink_pixels"], 0)

    def test_fill_can_sample_a_substantial_dark_color_region(self):
        from dataclasses import replace
        prepared = prepare_image(self.image(), TraceOptions())
        rgb = np.empty_like(prepared.rgb)
        rgb[:] = (45, 48, 55)
        rgb[:, 49:51] = (0, 0, 0)
        ink = np.zeros(rgb.shape[:2], bool)
        ink[:, 49:51] = True
        foreground = np.ones_like(ink)
        prepared = replace(prepared, rgb=rgb)
        selection = (foreground, ink, {"status": "detected"}, np.zeros_like(ink), None)
        adjusted, _ = _adjust_selection(prepared, selection, True, False)
        self.assertEqual(tuple(adjusted[4][50, 50]), (45, 48, 55))
        self.assertFalse(adjusted[1][50, 50])

    def test_defaults_and_explicit_legacy_value(self):
        self.assertTrue(TraceOptions(layer="colors").color_fill_under_ink)
        self.assertFalse(TraceOptions(layer="colors", color_fill_under_ink=False).color_fill_under_ink)
        self.assertFalse(TraceOptions().color_fill_under_ink)
        filled = convert_image(self.image(), TraceOptions(layer="colors", color_format="png"))
        self.assertEqual(Image.open(io.BytesIO(filled.png)).getpixel((60, 50))[3], 255)

    def test_transition_reconstruction_is_local_and_preserves_dark_fill(self):
        from dataclasses import replace
        prepared = prepare_image(self.image(), TraceOptions())
        rgb = np.empty_like(prepared.rgb)
        rgb[:] = (200, 120, 80)
        rgb[:, 49:51] = (0, 0, 0)
        rgb[:, 48] = (100, 60, 40)  # 50% blend of fill and black ink
        rgb[20:35, 75:90] = (20, 25, 30)  # legitimate dark fill
        foreground = np.ones(rgb.shape[:2], dtype=bool)
        ink = np.zeros_like(foreground)
        ink[:, 49:51] = True
        selection = (foreground, ink, {"status": "detected"}, np.zeros_like(ink), None)
        adjusted, metrics = _adjust_selection(replace(prepared, rgb=rgb), selection, True, False)
        self.assertEqual(tuple(adjusted[4][50, 48]), (200, 120, 80))
        self.assertEqual(tuple(adjusted[4][25, 80]), (20, 25, 30))
        self.assertGreater(metrics["cleaned_ink_transition_pixels"], 0)
        np.testing.assert_array_equal(adjusted[4][:, 60:], rgb[:, 60:])

    def test_options_require_color_layer(self):
        with self.assertRaises(ValueError):
            TraceOptions(color_fill_under_ink=True)
        with self.assertRaises(ValueError):
            TraceOptions(layer="colors", color_smooth=1)


if __name__ == "__main__":
    unittest.main()
