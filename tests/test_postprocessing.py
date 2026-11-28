"""Checks for optional cleanup of reconstructed drawing paths."""

import io
import unittest
from dataclasses import replace

from PIL import Image, ImageDraw

from svg_generator import ConversionError, TraceOptions, convert_image


def sample_image():
    image = Image.new("RGB", (180, 120), "white")
    draw = ImageDraw.Draw(image)
    draw.line((20, 60, 150, 60), fill="black", width=3)
    draw.line((30, 20, 34, 20), fill="black", width=3)
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


class PostprocessingTests(unittest.TestCase):
    def test_short_path_filter_is_optional_and_preserves_long_geometry(self):
        data = sample_image()
        options = TraceOptions(threshold=100)
        original = convert_image(data, options)
        self.assertEqual(original.svg, convert_image(data, replace(options, min_path_length=0)).svg)
        cleaned = convert_image(data, replace(options, min_path_length=12))
        self.assertEqual(cleaned.report["short_paths_removed"], 1)
        self.assertEqual(len(cleaned.strokes), 1)
        long_path = max(original.strokes, key=lambda s: s.length).points
        self.assertIn(cleaned.strokes[0].points, (long_path, tuple(reversed(long_path))))
        self.assertIn('fill="none"', cleaned.svg)

    def test_invalid_options_and_empty_result_are_reported(self):
        for value in (-1, 51, float("nan"), True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                TraceOptions(min_path_length=value)
        for settings in ({"layer": "colors"}, {"shadows_only": True}):
            with self.assertRaises(ValueError):
                TraceOptions(min_path_length=1, **settings)
        image = Image.new("RGB", (30, 30), "white")
        ImageDraw.Draw(image).line((10, 10, 14, 10), fill="black", width=3)
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        with self.assertRaises(ConversionError):
            convert_image(stream.getvalue(), TraceOptions(threshold=100, min_path_length=20))


if __name__ == "__main__":
    unittest.main()
