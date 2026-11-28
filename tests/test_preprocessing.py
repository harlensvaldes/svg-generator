"""Regression checks for independent experimental stroke preprocessing."""

import io
import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from svg_generator import ConversionError, TraceOptions, convert_image
from svg_generator.image import prepare_image
from svg_generator.preprocessing import METHODS, preprocess_stroke_mask


def image_bytes():
    image = Image.new("RGB", (120, 90), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((15, 15, 90, 70), outline="black", width=4, fill="#dfaa77")
    draw.line((30, 42, 72, 42), fill="black", width=2)
    draw.point((110, 8), fill="black")
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


class PreprocessingTests(unittest.TestCase):
    def test_methods_produce_valid_svg_and_leave_default_unchanged(self):
        data = image_bytes()
        base = TraceOptions(threshold=100, stroke_width=2)
        original = convert_image(data, base)
        self.assertEqual(original.svg, convert_image(data, replace(base, preprocessing="none")).svg)
        for method in METHODS[1:]:
            with self.subTest(method=method):
                result = convert_image(data, replace(base, preprocessing=method))
                self.assertIn('fill="none"', result.svg)
                self.assertEqual(result.report["preprocessing"]["method"], method)
                self.assertEqual((result.width, result.height), (120, 90))

    def test_components_removes_isolated_speck_but_keeps_lines(self):
        options = TraceOptions(threshold=100, preprocessing="components")
        prepared = prepare_image(image_bytes(), options)
        mask, report = preprocess_stroke_mask(prepared, options)
        self.assertFalse(mask[8, 110])
        self.assertTrue(mask[42, 50])
        self.assertGreaterEqual(report["removed_pixels"], 1)

    def test_automatic_preprocessing_respects_selected_threshold(self):
        image = Image.new("RGB", (160, 120), "white")
        ImageDraw.Draw(image).rectangle((20, 20, 140, 100), fill="#5f5f5f", outline="black", width=4)
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        options = TraceOptions(preprocessing="median")
        prepared = prepare_image(stream.getvalue(), options)
        mask, _ = preprocess_stroke_mask(prepared, options)
        self.assertEqual(prepared.threshold, 55)
        self.assertFalse(mask[60, 80])

    def test_hysteresis_keeps_weak_connected_ink_but_not_isolated_weak_ink(self):
        image = Image.new("RGB", (20, 12), "white")
        draw = ImageDraw.Draw(image)
        draw.line((2, 3, 4, 3), fill=(10, 10, 10))
        draw.line((5, 3, 7, 3), fill=(80, 80, 80))
        draw.line((13, 8, 15, 8), fill=(80, 80, 80))
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        options = TraceOptions(threshold=100, preprocessing="hysteresis")
        prepared = prepare_image(stream.getvalue(), options)
        mask, _ = preprocess_stroke_mask(prepared, options)
        self.assertTrue(mask[3, 7])
        self.assertFalse(mask[8, 14])

    def test_closing_can_bridge_one_pixel_gap(self):
        options = TraceOptions(threshold=100, preprocessing="closing")
        prepared = prepare_image(image_bytes(), options)
        mask = np.zeros_like(prepared.mask)
        mask[9:12, 3:7] = True
        mask[9:12, 8:12] = True
        mask, stats = preprocess_stroke_mask(replace(prepared, mask=mask), options)
        self.assertTrue(mask[10, 7])
        self.assertGreater(stats["added_pixels"], 0)

    def test_aligned_gaps_connects_only_unambiguous_facing_endpoints(self):
        options = TraceOptions(threshold=100, preprocessing="aligned_gaps")
        prepared = prepare_image(image_bytes(), options)
        mask = np.zeros_like(prepared.mask)
        mask[10, 3:8] = True
        mask[10, 10:15] = True
        # Parallel lines and facing endpoints in the wrong direction stay apart.
        mask[25, 3:8] = True
        mask[27, 8:13] = True
        result, stats = preprocess_stroke_mask(replace(prepared, mask=mask), options)
        self.assertTrue(result[10, 8] and result[10, 9])
        self.assertFalse(result[26, 8])
        self.assertEqual(stats["removed_pixels"], 0)

    def test_preprocessing_only_applies_to_drawing(self):
        for kwargs in ({"layer": "colors"}, {"shadows_only": True}):
            with self.assertRaises(ValueError):
                TraceOptions(preprocessing="median", **kwargs)
        with self.assertRaises(ValueError):
            TraceOptions(preprocessing="unknown")

    def test_empty_result_is_reported(self):
        image = Image.new("RGB", (12, 12), "white")
        image.putpixel((4, 4), (0, 0, 0))
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        with self.assertRaisesRegex(ConversionError, "removed all visible ink"):
            convert_image(stream.getvalue(), TraceOptions(threshold=55, preprocessing="components"))

    def test_cli_exports_method_and_mask_statistics(self):
        from svg_generator.__main__ import main

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, svg, report = root / "source.png", root / "result.svg", root / "report.json"
            source.write_bytes(image_bytes())
            self.assertEqual(main([str(source), "-o", str(svg), "--threshold", "100",
                                   "--preprocessing", "components", "--report", str(report)]), 0)
            metadata = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(metadata["preprocessing"]["method"], "components")
            self.assertGreater(metadata["preprocessing"]["removed_pixels"], 0)
            self.assertTrue(svg.exists())

    def test_transparent_pixels_are_not_turned_into_ink(self):
        image = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
        ImageDraw.Draw(image).rectangle((8, 8, 22, 22), fill=(0, 0, 0, 255))
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        for method in METHODS:
            options = TraceOptions(threshold=255, preprocessing=method)
            prepared = prepare_image(stream.getvalue(), options)
            mask, _ = preprocess_stroke_mask(prepared, options)
            self.assertFalse(mask[0, 0], method)
            self.assertFalse(mask[29, 29], method)


if __name__ == "__main__":
    unittest.main()
