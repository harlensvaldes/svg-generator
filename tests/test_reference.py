from pathlib import Path
import unittest

from PIL import Image, ImageChops, ImageFilter

from svg_generator import convert_image
from tests.test_engine import geometric_preview


class ReferenceTests(unittest.TestCase):
    def test_unicorn_default_conversion_preserves_ink_and_eye_whites(self):
        path = Path(__file__).parent / "fixtures/unicorn.png"
        result = convert_image(path.read_bytes())
        rgba = Image.open(path).convert("RGBA")
        source = Image.new("RGBA", rgba.size, "white")
        source.alpha_composite(rgba)
        source_mask = source.convert("L").point(lambda value: 255 if value < 150 else 0)
        rendered = geometric_preview(result)
        target_mask = rendered.point(lambda value: 255 if value < 150 else 0)
        tolerance = ImageFilter.MaxFilter(5)
        recall = ImageChops.multiply(source_mask, target_mask.filter(tolerance)).histogram()[255] / source_mask.histogram()[255]
        precision = ImageChops.multiply(target_mask, source_mask.filter(tolerance)).histogram()[255] / target_mask.histogram()[255]
        ink_area_ratio = target_mask.histogram()[255] / source_mask.histogram()[255]
        self.assertGreaterEqual(recall, 0.97, f"source coverage {recall:.4%}")
        self.assertGreaterEqual(precision, 0.97, f"stroke support {precision:.4%}")
        self.assertGreaterEqual(ink_area_ratio, 0.85, f"ink area ratio {ink_area_ratio:.4f}")
        self.assertLessEqual(ink_area_ratio, 1.15)
        # Fixture-specific observations stay in the test, never the converter.
        for center in ((453, 197), (525, 193)):
            with self.subTest(white_eye_detail=center):
                self.assertGreater(source.convert("L").getpixel(center), 200)
                self.assertGreater(rendered.getpixel(center), 180)


if __name__ == "__main__":
    unittest.main()
