"""Magenta line selection must not confuse dark fills for drawing ink."""

import io
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from svg_generator import ConversionError, TraceOptions, convert_image
from svg_generator.image import prepare_image
from svg_generator.preprocessing import preprocess_stroke_mask


def example_image():
    image = Image.new("RGBA", (96, 80), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((12, 12, 80, 65), fill=(24, 24, 24), outline=(255, 0, 200), width=4)
    draw.line((20, 30, 72, 30), fill=(232, 20, 178), width=3)
    draw.line((20, 45, 72, 45), fill=(255, 160, 235), width=2)
    draw.rectangle((27, 50, 34, 57), fill=(255, 120, 30))
    # Hidden RGB must never participate in selection.
    draw.point((3, 3), fill=(255, 0, 200, 0))
    data = io.BytesIO()
    image.save(data, format="PNG")
    return data.getvalue()


class MagentaInkTests(unittest.TestCase):
    def test_hue_mask_includes_variants_and_antialias_not_dark_fills(self):
        prepared = prepare_image(example_image(), TraceOptions(ink_mode="magenta"))
        for y, x in ((12, 30), (30, 30), (45, 30)):
            self.assertTrue(prepared.mask[y, x], (y, x))
        for y, x in ((20, 20), (53, 30), (3, 3), (5, 5)):
            self.assertFalse(prepared.mask[y, x], (y, x))
        self.assertEqual(prepared.color, "#000000")

    def test_sensitivity_changes_selection_and_default_is_compatible(self):
        from svg_generator.image import magenta_ink_mask
        rgb = np.array([[[255, 0, 255], [255, 240, 255], [255, 220, 235], [255, 255, 255]]], dtype=np.uint8)
        alpha = np.ones((1, 4), dtype=np.float32)
        low, default, high = (magenta_ink_mask(rgb, alpha, value) for value in (0, 50, 100))
        np.testing.assert_array_equal(default, magenta_ink_mask(rgb, alpha))
        self.assertTrue(np.all(~low | default))
        self.assertTrue(np.all(~default | high))
        self.assertFalse(default[0, 1])
        self.assertTrue(high[0, 1])
        self.assertFalse(high[0, 3])
        for value in (-1, 101, True):
            with self.assertRaises(ValueError):
                TraceOptions(magenta_sensitivity=value)

    def test_ignores_brightness_threshold_and_exports_black(self):
        data = example_image()
        low = TraceOptions(ink_mode="magenta", threshold=0)
        high = replace(low, threshold=255)
        self.assertTrue(np.array_equal(prepare_image(data, low).mask, prepare_image(data, high).mask))
        result = convert_image(data, low)
        self.assertTrue(result.strokes)
        self.assertTrue(all(stroke.color == "#000000" for stroke in result.strokes))
        self.assertIn('stroke="#000000"', result.svg)
        self.assertIsNone(result.report["threshold_used"])
        self.assertEqual(result.svg, convert_image(data, high).svg)

    def test_explicit_color_remains_available(self):
        result = convert_image(example_image(), TraceOptions(ink_mode="magenta", stroke_color="#123456"))
        self.assertTrue(all(stroke.color == "#123456" for stroke in result.strokes))

    def test_dark_texture_filter_is_explicitly_skipped(self):
        data = example_image()
        options = TraceOptions(ink_mode="magenta")
        result = convert_image(data, replace(options, suppress_dark_texture=True))
        self.assertEqual(result.svg, convert_image(data, options).svg)
        self.assertFalse(result.report["dark_texture"]["applied"])
        self.assertTrue(any("ignored" in warning for warning in result.warnings))

    def test_preprocessing_does_not_replace_ink_with_dark_fills(self):
        data = example_image()
        for method in ("hysteresis", "components", "sauvola", "median", "ridge"):
            with self.subTest(method=method):
                options = TraceOptions(ink_mode="magenta", preprocessing=method)
                prepared = prepare_image(data, options)
                mask, _ = preprocess_stroke_mask(prepared, options)
                self.assertFalse(mask[20, 20])
                self.assertTrue(mask.any())

    def test_missing_magenta_has_specific_error(self):
        image = Image.new("RGB", (20, 20), "black")
        data = io.BytesIO()
        image.save(data, format="PNG")
        with self.assertRaisesRegex(ConversionError, "magenta"):
            prepare_image(data.getvalue(), TraceOptions(ink_mode="magenta"))

    def test_cli_accepts_magenta_and_outputs_black(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, target = Path(temporary) / "source.png", Path(temporary) / "traces.svg"
            source.write_bytes(example_image())
            result = subprocess.run(
                [sys.executable, "-m", "svg_generator", str(source), "-o", str(target),
                 "--ink-mode", "magenta", "--threshold", "0"],
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('stroke="#000000"', target.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
