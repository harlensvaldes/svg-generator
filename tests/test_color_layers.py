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
from svg_generator.color_regions import _foreground_mask, _path_for_mask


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
    def test_mouse_bold_outlines_are_not_mistaken_for_color(self):
        reference = Path(__file__).resolve().parent.parent / 'examples/referencias/raton-filosofo/raton-original.png'
        result = convert_image(reference.read_bytes(), TraceOptions(layer='colors', color_format='png'))
        with Image.open(io.BytesIO(result.png)) as output:
            rgba = np.asarray(output.convert('RGBA'))
            luminance = rgba[..., :3] @ np.array([.299, .587, .114])
            self.assertLess(np.count_nonzero((rgba[..., 3] > 0) & (luminance < 50)), 20000)
            self.assertEqual(tuple(rgba[50, 50]), (0, 0, 0, 0))
            self.assertEqual(tuple(rgba[250, 550]), (255, 255, 255, 255))
            self.assertEqual(tuple(rgba[220, 250]), (253, 158, 117, 255))
            self.assertEqual(tuple(rgba[800, 600]), (145, 203, 238, 255))
            self.assertEqual(rgba[285, 622, 3], 0)

    def test_near_black_dense_fill_survives_without_fabricating_gray_outlines(self):
        image = Image.new('RGB', (160, 100), 'white')
        draw = ImageDraw.Draw(image)
        draw.rectangle((10, 10, 150, 90), fill='#e6bba0')
        draw.rectangle((40, 25, 120, 75), fill='#0c0e10')
        for x in range(40, 121, 8):
            draw.rectangle((x, 25, min(x + 4, 120), 75), fill='black')
        stream = io.BytesIO()
        image.save(stream, format='PNG')
        result = convert_image(stream.getvalue(), TraceOptions(layer='colors', color_format='png'))
        with Image.open(io.BytesIO(result.png)) as output:
            rgba = np.asarray(output.convert('RGBA'))
            self.assertGreater(np.mean(rgba[30:70, 45:115, 3] > 0), 0.90)
            self.assertEqual(rgba[0, 0, 3], 0)

    def test_single_pixel_color_contours_are_skipped_without_losing_larger_regions(self):
        from skimage.measure import approximate_polygon, find_contours
        # Exhaust all local 3x3 binary configurations: a five-point contour
        # must always be discarded by the existing 0.75-pixel simplification.
        for bits in range(512):
            mask = np.array([(bits >> i) & 1 for i in range(9)], dtype=np.uint8).reshape(3, 3)
            for contour in find_contours(np.pad(mask, 1), 0.5, fully_connected='high'):
                if len(contour) == 5:
                    self.assertLess(len(approximate_polygon(contour, tolerance=0.75)), 4)
        isolated = np.zeros((8, 8), dtype=bool)
        isolated[2, 2] = True
        self.assertEqual(_path_for_mask(isolated), '')
        isolated[2, 3] = True
        self.assertTrue(_path_for_mask(isolated))

    def test_dense_dark_reconstruction_does_not_paint_over_outer_silhouette(self):
        image = Image.new('RGB', (200, 130), 'white')
        draw = ImageDraw.Draw(image)
        draw.rectangle((20, 15, 180, 115), fill='#454545')
        for x in range(20, 181, 8):
            draw.rectangle((x, 15, min(x + 4, 180), 115), fill='black')
        stream = io.BytesIO()
        image.save(stream, format='PNG')
        data = stream.getvalue()
        auto = convert_image(data, TraceOptions(layer='colors', color_format='png'))
        svg = convert_image(data, TraceOptions(layer='colors', color_format='svg'))
        keep = convert_image(data, TraceOptions(layer='colors', color_format='png', color_background='keep'))
        with Image.open(io.BytesIO(auto.png)) as output:
            self.assertEqual(output.getpixel((20, 60))[3], 0)
            self.assertEqual(output.getpixel((60, 15))[3], 0)
            self.assertEqual(output.getpixel((60, 60))[3], 255)
        with Image.open(io.BytesIO(keep.png)) as output:
            self.assertEqual(output.getpixel((20, 60))[3], 255)
        self.assertEqual(auto.report['colors']['reconstructed_dark_pixels'], svg.report['colors']['reconstructed_dark_pixels'])

    def test_gray_hatching_uses_local_gray_without_filling_isolated_outlines(self):
        image = Image.new("RGB", (240, 160), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((20, 15, 220, 145), fill="#e6bba0")
        draw.rectangle((50, 35, 190, 120), fill="#b4b4b4")
        for x in range(55, 190, 9):
            draw.line((x, 40, x, 115), fill="black", width=3)
        draw.line((30, 30, 30, 130), fill="black", width=2)
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        png = convert_image(stream.getvalue(), TraceOptions(layer="colors", color_format="png"))
        svg = convert_image(stream.getvalue(), TraceOptions(layer="colors", color_format="svg"))
        with Image.open(io.BytesIO(png.png)) as result:
            self.assertEqual(result.getpixel((64, 70)), (180, 180, 180, 255))
            self.assertEqual(result.getpixel((30, 70))[3], 0)
            self.assertEqual(result.getpixel((0, 0))[3], 0)
            self.assertEqual(result.getpixel((40, 70)), (230, 187, 160, 255))
        self.assertEqual(png.report["colors"]["reconstructed_dark_pixels"], svg.report["colors"]["reconstructed_dark_pixels"])
        self.assertNotIn("#000000", {path.get("fill") for path in ET.fromstring(svg.svg)})

    def test_dense_hatching_reconstructs_color_in_both_formats(self):
        image = Image.new("RGB", (160, 100), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((10, 10, 150, 90), fill="#e6bba0")
        draw.rectangle((40, 25, 120, 75), fill="#454545")
        for x in range(40, 121, 8):
            draw.rectangle((x, 25, min(x + 4, 120), 75), fill="black")
        draw.line((20, 20, 20, 80), fill="black", width=2)
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        data = stream.getvalue()
        png = convert_image(data, TraceOptions(layer="colors", color_format="png"))
        svg = convert_image(data, TraceOptions(layer="colors", color_format="svg"))
        self.assertGreater(png.report["colors"]["reconstructed_dark_pixels"], 0)
        self.assertEqual(png.report["colors"]["reconstructed_dark_pixels"], svg.report["colors"]["reconstructed_dark_pixels"])
        with Image.open(io.BytesIO(png.png)) as result:
            self.assertEqual(result.getpixel((20, 50))[3], 0)
            self.assertEqual(result.getpixel((0, 0))[3], 0)
            self.assertEqual(result.getpixel((60, 50))[3], 255)
        self.assertTrue(all(path.get("stroke") == "none" for path in ET.fromstring(svg.svg)))

    def test_marti_dark_hair_is_reconstructed_and_background_stays_transparent(self):
        reference = Path(__file__).resolve().parent.parent / "examples/referencias/Marti/Marti.jpg"
        result = convert_image(reference.read_bytes(), TraceOptions(layer="colors", color_format="png"))
        with Image.open(io.BytesIO(result.png)) as output:
            pixels = np.asarray(output.convert("RGBA"))
            self.assertEqual(output.size, (896, 1200))
            self.assertEqual(pixels[100, 100, 3], 0)
            # These regions were largely transparent when dense hatching was
            # mistaken for individual strokes; skin remains unchanged.
            self.assertGreater(np.mean(pixels[105:320, 300:640, 3] > 0), 0.8)
            self.assertGreater(np.mean(pixels[535:600, 405:650, 3] > 0), 0.85)
            with Image.open(reference) as original:
                self.assertEqual(tuple(pixels[250, 470, :3]), original.convert("RGB").getpixel((470, 250)))
        self.assertGreater(result.report["colors"]["reconstructed_dark_pixels"], 0)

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
        self.assertEqual(result.report["colors"]["method"], "reconstructed-neutral-regions-rgba-v5")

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
