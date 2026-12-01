"""Full-canvas PNG exports preserve the source pixel coordinate system."""
import base64
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from PIL import Image, ImageDraw

from studio.app import _convert
from svg_generator import TraceOptions, convert_image


class ColorCanvasAlignmentTests(unittest.TestCase):
    def test_studio_png_preserves_source_canvas_and_pixel_coordinates(self):
        source = Image.new("RGB", (160, 100), "white")
        ImageDraw.Draw(source).rectangle((97, 13, 128, 42), fill="#d88a41", outline="black", width=3)
        buffer = io.BytesIO()
        source.save(buffer, format="PNG")
        data = buffer.getvalue()

        engine = convert_image(data, TraceOptions(layer="colors", color_format="png"))
        result = _convert(data, 55, None, "trace", True, .65, 6, filename="test.png")
        exported = base64.b64decode(result["color_export_png"])
        with Image.open(io.BytesIO(exported)) as color:
            self.assertEqual(color.size, source.size)
            self.assertEqual(color.getpixel((110, 25)), (*source.getpixel((110, 25)), 255))
            self.assertEqual(color.getpixel((0, 0))[3], 0)
            with Image.open(io.BytesIO(engine.png)) as original_canvas:
                self.assertEqual(color.tobytes(), original_canvas.tobytes())
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(result["zip"]))) as archive:
            self.assertEqual(archive.read("test/test-color.png"), exported)
            with Image.open(io.BytesIO(archive.read("test/test-sombras.png"))) as shadows:
                self.assertEqual(shadows.size, source.size)

    def test_cli_png_report_uses_full_source_dimensions(self):
        from svg_generator.__main__ import main
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output, report = root / "source.png", root / "color.png", root / "report.json"
            image = Image.new("RGB", (160, 100), "white")
            ImageDraw.Draw(image).rectangle((97, 13, 128, 42), fill="#d88a41", outline="black", width=3)
            image.save(source)
            self.assertEqual(main([str(source), "-o", str(output), "--layer", "colors", "--report", str(report)]), 0)
            metadata = json.loads(report.read_text(encoding="utf-8"))
            with Image.open(output) as color:
                self.assertEqual(color.size, image.size)
                self.assertEqual(color.getpixel((110, 25)), (*image.getpixel((110, 25)), 255))
            self.assertEqual((metadata["width"], metadata["height"]), image.size)


if __name__ == "__main__":
    unittest.main()
