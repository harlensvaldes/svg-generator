"""Behavioral checks for the separate stroke and flat-color exports."""

import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw
import numpy as np

from svg_generator import TraceOptions, convert_image
from svg_generator.color_regions import _foreground_mask


def sample():
    image = Image.new("RGB", (160, 100), "white")
    draw = ImageDraw.Draw(image)
    for index, color in enumerate(("#ff0000", "#0000ff", "#506830")):
        x = 10 + index * 50
        draw.rectangle((x, 15, x + 35, 80), fill=color, outline="black", width=4)
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


class ColorLayerTests(unittest.TestCase):
    def test_thin_dark_details_near_fills_survive_without_preserving_black_ink(self):
        image = Image.new("RGB", (160, 120), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((25, 20, 135, 100), fill="#e6bba0", outline="black", width=2)
        draw.rectangle((40, 32, 85, 75), fill="#0c0e10", outline="black", width=2)
        # Thin, disconnected strands near the larger dark area and a distant line.
        draw.rectangle((88, 40, 89, 50), fill="#262729")
        draw.rectangle((92, 55, 93, 65), fill="#262729")
        draw.line((120, 35, 120, 80), fill="#262729", width=2)
        draw.line((60, 40, 60, 70), fill="black", width=2)
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        result = convert_image(stream.getvalue(), TraceOptions(layer="colors", color_format="png"))
        with Image.open(io.BytesIO(result.png)) as output:
            self.assertEqual(output.getpixel((50, 50)), (12, 14, 16, 255))
            self.assertEqual(output.getpixel((88, 45)), (38, 39, 41, 255))
            self.assertEqual(output.getpixel((92, 60)), (38, 39, 41, 255))
            self.assertEqual(output.getpixel((60, 50))[3], 0)
            self.assertEqual(output.getpixel((120, 50))[3], 0)
            self.assertEqual(output.getpixel((0, 0))[3], 0)

    def test_dark_gray_fills_survive_while_black_lines_and_background_are_removed(self):
        image = Image.new("RGB", (180, 140), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((20, 15, 160, 125), fill="#292d36", outline="black", width=3)
        draw.rectangle((45, 35, 100, 80), fill="#34302c", outline="black", width=3)
        draw.line((115, 35, 115, 100), fill="black", width=3)
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        data = stream.getvalue()
        png = convert_image(data, TraceOptions(layer="colors", color_format="png"))
        with Image.open(io.BytesIO(png.png)) as output:
            self.assertEqual(output.getpixel((0, 0))[3], 0)
            self.assertEqual(output.getpixel((30, 50)), (41, 45, 54, 255))
            self.assertEqual(output.getpixel((70, 50)), (52, 48, 44, 255))
            self.assertEqual(output.getpixel((20, 50))[3], 0)
            self.assertEqual(output.getpixel((115, 55))[3], 0)
        svg = convert_image(data, TraceOptions(layer="colors", color_count=16))
        fills = {path.attrib["fill"] for path in ET.fromstring(svg.svg)}
        self.assertTrue({"#292d36", "#34302c"}.issubset(fills), fills)
        self.assertNotIn("#000000", fills)

    def test_antialiased_gray_fringe_is_removed_without_erasing_interior_colors(self):
        image = Image.new("RGB", (100, 80), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((15, 10, 85, 70), fill="#a0a0a0", outline="black", width=3)
        # Gray levels at distances one and two from the black outline mimic
        # antialiased edge pixels; a separate gray interior must survive.
        image.putpixel((18, 30), (150, 150, 150))
        image.putpixel((19, 30), (210, 210, 210))
        image.putpixel((18, 35), (210, 145, 110))
        image.putpixel((18, 40), (250, 250, 250))
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        result = convert_image(stream.getvalue(), TraceOptions(layer="colors", color_format="png"))
        with Image.open(io.BytesIO(result.png)) as output:
            self.assertEqual(output.getpixel((18, 30))[3], 0)
            self.assertEqual(output.getpixel((19, 30))[3], 0)
            self.assertEqual(output.getpixel((25, 30)), (160, 160, 160, 255))
            self.assertEqual(output.getpixel((18, 35)), (210, 145, 110, 255))
            self.assertEqual(output.getpixel((18, 40)), (250, 250, 250, 255))

    def test_saturated_dark_colors_survive_without_black_outlines(self):
        result = convert_image(sample(), TraceOptions(layer="colors", color_count=16))
        root = ET.fromstring(result.svg)
        paths = list(root)
        fills = {path.attrib["fill"] for path in paths}
        self.assertTrue({"#ff0000", "#0000ff", "#506830"}.issubset(fills), fills)
        self.assertNotIn("#000000", fills)
        self.assertTrue(all(path.attrib["stroke"] == "none" for path in paths))
        self.assertTrue(all(path.attrib["fill-rule"] == "evenodd" for path in paths))
        self.assertEqual(root.attrib["viewBox"], "0 0 160 100")
        self.assertEqual(result.report["colors"]["region_path_count"], len(paths))

    def test_cli_exports_aligned_layers_and_report(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder / "sample.png"
            source.write_bytes(sample())
            for layer in ("strokes", "colors"):
                result = subprocess.run(
                    [sys.executable, "-m", "svg_generator", str(source), "-o", str(folder / f"{layer}.svg"),
                     "--layer", layer, "--report", str(folder / f"{layer}.json")],
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
            strokes = ET.parse(folder / "strokes.svg").getroot()
            colors = ET.parse(folder / "colors.svg").getroot()
            self.assertEqual(strokes.attrib["viewBox"], colors.attrib["viewBox"])
            self.assertGreater(len(strokes), 0)
            self.assertGreater(len(colors), 0)
            report = json.loads((folder / "colors.json").read_text(encoding="utf-8"))
            self.assertEqual(report["output_mode"], "colors_only")
            self.assertEqual(report["path_count"], len(colors))

    def test_png_has_transparent_background_and_original_colors(self):
        image = Image.new("RGBA", (100, 80), (144, 218, 253, 255))
        draw = ImageDraw.Draw(image)
        draw.rectangle((20, 10, 80, 70), fill=(80, 104, 48, 255), outline="black", width=4)
        draw.rectangle((40, 30, 60, 50), fill=(255, 255, 255, 255))
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        result = convert_image(stream.getvalue(), TraceOptions(layer="colors", color_format="png"))
        self.assertEqual(result.svg, "")
        with Image.open(io.BytesIO(result.png)) as output:
            self.assertEqual(output.size, image.size)
            self.assertEqual(output.getpixel((0, 0))[3], 0)
            self.assertEqual(output.getpixel((20, 20))[3], 0)
            self.assertEqual(output.getpixel((30, 20)), (80, 104, 48, 255))
            self.assertEqual(output.getpixel((50, 40)), (255, 255, 255, 255))
        self.assertEqual(result.report["colors"]["method"], "original-pixels-rgba-v1")

    def test_cli_infers_png_and_preserves_alpha_in_report(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source, output, report = folder / "in.png", folder / "out.png", folder / "report.json"
            source.write_bytes(sample())
            run = subprocess.run([sys.executable, "-m", "svg_generator", str(source), "-o", str(output),
                                  "--layer", "colors", "--report", str(report)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            with Image.open(output) as image:
                self.assertEqual(image.size, (160, 100))
                self.assertEqual(image.getpixel((0, 0))[3], 0)
            data = json.loads(report.read_text(encoding="utf-8"))
            self.assertIn("png_sha256", data)
            self.assertEqual(data["options"]["color_format"], "png")
            run = subprocess.run([sys.executable, "-m", "svg_generator", str(source), "-o", str(folder / "bad.png")],
                                 capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse((folder / "bad.png").exists())

    def test_png_preserves_semitransparent_pixels(self):
        image = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
        ImageDraw.Draw(image).rectangle((5, 5, 34, 34), fill=(200, 60, 40, 128))
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        result = convert_image(stream.getvalue(), TraceOptions(layer="colors", color_format="png"))
        with Image.open(io.BytesIO(result.png)) as output:
            self.assertEqual(output.getpixel((20, 20)), (200, 60, 40, 128))
            self.assertEqual(output.getpixel((0, 0)), (0, 0, 0, 0))

    def test_png_is_restored_if_report_replacement_fails(self):
        import os
        from svg_generator.__main__ import main
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source, output, report = folder / "in.png", folder / "out.png", folder / "out.json"
            source.write_bytes(sample())
            output.write_bytes(b"old png")
            report.write_text("old report", encoding="utf-8")
            real_replace = os.replace
            failed = False

            def fail_report_once(src, dst):
                nonlocal failed
                if Path(dst) == report and not failed:
                    failed = True
                    raise OSError("simulated report replacement failure")
                return real_replace(src, dst)

            with patch("svg_generator.__main__.os.replace", side_effect=fail_report_once):
                code = main([str(source), "-o", str(output), "--layer", "colors", "--report", str(report)])
            self.assertEqual(code, 2)
            self.assertEqual(output.read_bytes(), b"old png")
            self.assertEqual(report.read_text(encoding="utf-8"), "old report")

    def test_invalid_color_layer_combinations_are_rejected(self):
        with self.assertRaises(ValueError):
            TraceOptions(layer="colors", shadows=True)
        with self.assertRaises(ValueError):
            TraceOptions(layer="colors", color_count=1)
        with self.assertRaises(ValueError):
            TraceOptions(layer="colors", color_background="invalid")

    def test_uniform_colored_background_and_small_decoration_are_removed(self):
        image = Image.new("RGB", (160, 120), "#90dafd")
        draw = ImageDraw.Draw(image)
        draw.rectangle((40, 20, 120, 105), fill="#506830", outline="black", width=3)
        draw.rectangle((60, 35, 100, 55), fill="white", outline="black", width=2)
        draw.rectangle((8, 8, 20, 20), fill="red")
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        auto = convert_image(stream.getvalue(), TraceOptions(layer="colors"))
        fills = {path.attrib["fill"] for path in ET.fromstring(auto.svg)}
        self.assertIn("#506830", fills)
        self.assertIn("#ffffff", fills)
        self.assertNotIn("#90dafd", fills)
        self.assertNotIn("#ff0000", fills)
        self.assertEqual(auto.report["colors"]["background"]["status"], "detected")
        kept = convert_image(stream.getvalue(), TraceOptions(layer="colors", color_background="keep"))
        kept_fills = {path.attrib["fill"] for path in ET.fromstring(kept.svg)}
        self.assertIn("#90dafd", kept_fills)
        self.assertIn("#ff0000", kept_fills)

    def test_two_large_characters_and_transparent_background(self):
        rgb = np.full((80, 150, 3), 255, dtype=np.uint8)
        alpha = np.zeros((80, 150), dtype=np.float32)
        alpha[10:70, 10:60] = 1
        alpha[15:65, 90:140] = 1
        mask, report = _foreground_mask(rgb, alpha)
        self.assertEqual(report["components_kept"], 2)
        self.assertTrue(mask[30, 30] and mask[30, 100])
        self.assertFalse(mask[0, 0])

    def test_ambiguous_border_is_not_silently_removed(self):
        rgb = np.zeros((40, 40, 3), dtype=np.uint8)
        rgb[:, :20] = (255, 0, 0)
        rgb[:, 20:] = (0, 0, 255)
        mask, report = _foreground_mask(rgb, np.ones((40, 40)))
        self.assertEqual(report["status"], "undetected")
        self.assertTrue(mask.all())


if __name__ == "__main__":
    unittest.main()
