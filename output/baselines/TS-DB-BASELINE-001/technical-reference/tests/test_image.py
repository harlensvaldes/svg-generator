import importlib
import io
import unittest

import numpy as np
from PIL import Image, ImageDraw


def encoded(image, format="PNG", **kwargs):
    stream = io.BytesIO()
    image.save(stream, format=format, **kwargs)
    return stream.getvalue()


class ImagePreparationTests(unittest.TestCase):
    def test_automatic_threshold_distinguishes_black_ink_from_dark_fill(self):
        Options, _, prepare = self.load_api()
        image = Image.new("RGB", (160, 120), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((20, 20, 140, 100), fill=(95, 95, 95), outline="black", width=4)
        result = prepare(encoded(image), Options())
        self.assertTrue(result.mask[20, 80])
        self.assertFalse(result.mask[60, 80])
        self.assertEqual(result.threshold, 55)
        manual = prepare(encoded(image), Options(threshold=110))
        self.assertTrue(manual.mask[60, 80])
        self.assertEqual(manual.threshold, 110)

    def test_automatic_threshold_keeps_light_gray_ink_without_black(self):
        Options, _, prepare = self.load_api()
        image = Image.new("RGB", (160, 120), "white")
        ImageDraw.Draw(image).line((20, 60, 140, 60), fill=(150, 150, 150), width=3)
        result = prepare(encoded(image), Options())
        self.assertTrue(result.mask[60, 80])
        self.assertGreaterEqual(result.threshold, 150)

    def test_automatic_threshold_preserves_sparse_gray_details_with_black_lines(self):
        Options, _, prepare = self.load_api()
        image = Image.new("RGB", (200, 160), "white")
        draw = ImageDraw.Draw(image)
        draw.line((10, 40, 190, 40), fill="black", width=3)
        draw.line((10, 100, 190, 100), fill=(130, 130, 130), width=2)
        result = prepare(encoded(image), Options())
        self.assertTrue(result.mask[40, 100])
        self.assertTrue(result.mask[100, 100])

    def test_dark_fill_cleanup_keeps_border_and_separate_ink(self):
        from svg_generator.tracing import suppress_dark_fill_texture
        Options, _, prepare = self.load_api()
        image = Image.new('RGB', (180, 140), 'white')
        draw = ImageDraw.Draw(image)
        draw.rectangle((35, 25, 145, 115), fill=(45, 45, 45), outline='black', width=4)
        draw.line((10, 15, 10, 125), fill='black', width=3)
        prepared = prepare(encoded(image), Options(threshold=55, ink_mode='neutral'))
        filtered, removed = suppress_dark_fill_texture(prepared)
        self.assertGreater(removed, 0)
        self.assertFalse(filtered[70, 90])
        self.assertTrue(filtered[25, 90])
        self.assertTrue(filtered[70, 10])
        self.assertTrue(prepared.mask[70, 90])  # Shared input stays unchanged.

    def test_dark_fill_cleanup_excludes_gray_up_to_black_lines(self):
        from svg_generator.tracing import suppress_dark_fill_texture
        Options, _, prepare = self.load_api()
        image = Image.new('RGB', (200, 160), 'white')
        draw = ImageDraw.Draw(image)
        draw.rectangle((25, 20, 155, 140), fill=(49, 49, 49), outline='black', width=5)
        draw.line((70, 25, 70, 135), fill='black', width=3)
        draw.line((175, 25, 175, 135), fill=(49, 49, 49), width=2)
        prepared = prepare(encoded(image), Options(threshold=90, ink_mode='neutral'))
        filtered, _ = suppress_dark_fill_texture(prepared)
        self.assertFalse(filtered[21 + 5, 80])  # Fill immediately inside the border.
        self.assertFalse(filtered[80, 72])      # Fill immediately beside a fold.
        self.assertTrue(filtered[80, 70])       # The black fold remains.
        self.assertTrue(filtered[20, 80])       # The black outline remains.
        self.assertTrue(filtered[80, 175])      # Isolated thin gray ink remains.

    def load_api(self):
        try:
            models = importlib.import_module("svg_generator.models")
            image = importlib.import_module("svg_generator.image")
        except ModuleNotFoundError:
            self.fail("Image conversion is not implemented yet")
        return models.TraceOptions, models.ConversionError, image.prepare_image

    def test_white_and_transparent_background_have_the_same_ink(self):
        Options, _, prepare = self.load_api()
        opaque = Image.new("RGB", (32, 24), "white")
        transparent = Image.new("RGBA", (32, 24), (0, 0, 0, 0))
        ImageDraw.Draw(opaque).line((5, 10, 25, 10), fill="black", width=5)
        ImageDraw.Draw(transparent).line((5, 10, 25, 10), fill="black", width=5)
        left = prepare(encoded(opaque), Options())
        right = prepare(encoded(transparent), Options())
        self.assertEqual((left.width, left.height), (32, 24))
        np.testing.assert_array_equal(left.mask, right.mask)
        self.assertEqual(int(left.mask.sum()), 105)
        self.assertFalse(left.mask[0, 0])

    def test_transparent_hidden_rgb_is_not_ink_and_color_is_preserved(self):
        Options, _, prepare = self.load_api()
        image = Image.new("RGBA", (32, 24), (255, 0, 0, 0))
        ImageDraw.Draw(image).line((5, 10, 25, 10), fill="#183449", width=5)
        result = prepare(encoded(image), Options())
        self.assertEqual(int(result.mask.sum()), 105)
        self.assertEqual(result.color, "#183449")
        self.assertFalse(result.mask[0, 0])

    def test_jpeg_is_decoded_without_treating_white_as_ink(self):
        Options, _, prepare = self.load_api()
        image = Image.new("RGB", (32, 24), "white")
        ImageDraw.Draw(image).line((5, 10, 25, 10), fill="black", width=5)
        result = prepare(encoded(image, "JPEG", quality=95), Options())
        self.assertTrue(result.mask[10, 15])
        self.assertFalse(result.mask[0, 0])
        self.assertLess(int(result.mask.sum()), 150)

    def test_corrupt_blank_and_transparent_images_are_errors(self):
        Options, Error, prepare = self.load_api()
        for data in (b"", b"not an image", encoded(Image.new("RGB", (20, 20), "white")),
                     encoded(Image.new("RGBA", (20, 20), (0, 0, 0, 0)))):
            with self.subTest(data_length=len(data)), self.assertRaises(Error):
                prepare(data, Options())

    def test_pixel_limit_is_enforced(self):
        Options, Error, prepare = self.load_api()
        image = Image.new("RGB", (32, 24), "black")
        with self.assertRaises(Error):
            prepare(encoded(image), Options(max_pixels=100))

    def test_invalid_options_fail_before_processing(self):
        Options, _, _ = self.load_api()
        for kwargs in ({"threshold": -1}, {"threshold": 256}, {"threshold": True},
                       {"stroke_width": 0}, {"stroke_width": float("nan")},
                       {"simplify_tolerance": -1}, {"simplify_tolerance": float("inf")},
                       {"stroke_color": "not-a-color"}, {"max_pixels": 0},
                       {"suppress_dark_texture": "yes"},
                       {"layer": "colors", "suppress_dark_texture": True},
                       {"shadows_only": True, "suppress_dark_texture": True}):
            with self.subTest(options=kwargs), self.assertRaises(ValueError):
                Options(**kwargs)

    def test_exif_orientation_is_applied(self):
        Options, _, prepare = self.load_api()
        image = Image.new("RGB", (10, 20), "white")
        ImageDraw.Draw(image).line((5, 4, 5, 15), fill="black", width=3)
        exif = Image.Exif()
        exif[274] = 6
        result = prepare(encoded(image, "JPEG", exif=exif), Options())
        self.assertEqual((result.width, result.height), (20, 10))

    def test_multiple_ink_colors_are_reported(self):
        Options, _, prepare = self.load_api()
        image = Image.new("RGB", (40, 24), "white")
        draw = ImageDraw.Draw(image)
        draw.line((5, 8, 35, 8), fill="red", width=3)
        draw.line((5, 16, 35, 16), fill="blue", width=3)
        result = prepare(encoded(image), Options())
        self.assertTrue(result.mask[8, 20])
        self.assertTrue(result.mask[16, 20])
        self.assertTrue(result.warnings)

    def test_16_bit_grayscale_png_retains_dark_ink(self):
        Options, _, prepare = self.load_api()
        pixels = np.full((24, 32), 65535, dtype=np.uint16)
        pixels[9:14, 5:26] = 8192
        result = prepare(encoded(Image.fromarray(pixels)), Options())
        self.assertTrue(result.mask[11, 15])
        self.assertFalse(result.mask[0, 0])
        self.assertEqual(result.color, "#202020")

    def test_antialiasing_of_one_color_is_not_reported_as_multicolor(self):
        Options, _, prepare = self.load_api()
        image = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
        ImageDraw.Draw(image).line((40, 200, 360, 200), fill="#183449", width=20)
        image = image.resize((100, 100), Image.Resampling.LANCZOS)
        result = prepare(encoded(image), Options())
        self.assertFalse(result.warnings)


if __name__ == "__main__":
    unittest.main()
