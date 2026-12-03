"""Integration checks for the local Studio's engine adapter."""

import base64
import asyncio
import io
from time import monotonic, sleep
from threading import Event
import unittest
from unittest.mock import patch
import zipfile
from xml.etree import ElementTree

from PIL import Image, ImageDraw

from fastapi import UploadFile
from studio.app import JOBS, _convert, _package_name, _resize_outer, _run_job, create_job, job_status, cancel_job
from svg_generator import ConversionError, TraceOptions, convert_image
from svg_generator.image import prepare_image


def image_bytes():
    image = Image.new("RGB", (100, 120), "white")
    ImageDraw.Draw(image).ellipse((15, 15, 85, 85), outline="black", fill="#f4bc77", width=3)
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


class StudioTests(unittest.TestCase):
    def test_optional_color_adjustments_propagate_to_both_exports(self):
        data = image_bytes()
        kwargs = dict(color_fill_under_ink=True, color_smooth=True)
        png = _convert(data, 55, None, "trace", False, .65, 6, color_format="png", **kwargs)
        svg = _convert(data, 55, None, "trace", False, .65, 6, color_format="svg", **kwargs)
        both = _convert(data, 55, None, "trace", False, .65, 6, color_format="both", **kwargs)
        self.assertEqual(both["files"]["color.png"], png["files"]["color.png"])
        self.assertEqual(both["files"]["color.svg"], svg["files"]["color.svg"])
        self.assertIsInstance(both["suggest_texture_reduction"], bool)

    def test_combined_color_formats_share_selection_and_match_individual_exports(self):
        from svg_generator.color_regions import _color_selection
        data = image_bytes()
        png = _convert(data, 55, None, "trace", False, .65, 6, color_format="png")
        svg = _convert(data, 55, None, "trace", False, .65, 6, color_format="svg")
        with patch("studio.app._color_selection", wraps=_color_selection) as selection:
            both = _convert(data, 55, None, "trace", False, .65, 6, color_format="both")
        self.assertEqual(selection.call_count, 1)
        self.assertEqual(both["files"]["color.png"], png["files"]["color.png"])
        self.assertEqual(both["files"]["color.svg"], svg["files"]["color.svg"])

    def test_shared_color_selection_does_not_mutate_reconstructed_pixels(self):
        from svg_generator.color_regions import _color_selection, color_layer, color_png
        image = Image.new("RGB", (160, 100), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((10, 10, 150, 90), fill="#e6bba0")
        draw.rectangle((40, 25, 120, 75), fill="#454545")
        for x in range(40, 121, 8):
            draw.rectangle((x, 25, min(x + 4, 120), 75), fill="black")
        data = io.BytesIO()
        image.save(data, format="PNG")
        prepared = prepare_image(data.getvalue(), TraceOptions())
        shared = _color_selection(prepared, "auto")
        self.assertIsNotNone(shared[-1])
        expected_png, _ = color_png(prepared)
        expected_svg, _ = color_layer(prepared)
        actual_svg, _ = color_layer(prepared, _selection=shared)
        actual_png, _ = color_png(prepared, _selection=shared)
        self.assertEqual(actual_png, expected_png)
        self.assertEqual(actual_svg, expected_svg)

    def test_mask_preview_matches_the_actual_preprocessed_tracing_mask(self):
        from svg_generator.preprocessing import preprocess_stroke_mask
        data = image_bytes()
        result = _convert(data, 90, None, "trace", False, .65, 6, preprocessing="median")
        options = TraceOptions(threshold=90, preprocessing="median")
        prepared = prepare_image(data, options)
        mask, _ = preprocess_stroke_mask(prepared, options)
        with Image.open(io.BytesIO(base64.b64decode(result["mask_preview_png"]))) as preview:
            self.assertEqual(preview.size, (100, 120))
            self.assertEqual(preview.convert("L").tobytes(), (255 - mask.astype("uint8") * 255).tobytes())
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(result["zip"]))) as archive:
            self.assertFalse(any("mask" in name for name in archive.namelist()))

    def test_live_mask_matches_generation_without_tracing(self):
        from studio.app import _preview_mask
        data = image_bytes()
        for threshold, preprocessing, pupils, suppress in ((90, "none", "trace", False),
                (55, "median", "trace", False), (None, "none", "circles", True)):
            with self.subTest(threshold=threshold, preprocessing=preprocessing, pupils=pupils, suppress=suppress):
                generated = _convert(data, threshold, None, pupils, False, .65, 6,
                    ink_mode="neutral", preprocessing=preprocessing, suppress_dark_texture=suppress)
                with patch("svg_generator.engine.extract_strokes", side_effect=AssertionError("must not trace")):
                    preview = _preview_mask(data, threshold, "neutral", preprocessing, suppress, pupils)
                self.assertEqual(preview["mask_preview_png"], generated["mask_preview_png"])
                self.assertEqual(preview["threshold_used"], generated["threshold_used"])
                self.assertEqual((preview["width"], preview["height"]), (100, 120))

    def test_live_mask_matches_magenta_generation_and_validates_options(self):
        from studio.app import _preview_mask
        image = Image.new("RGB", (90, 70), "white")
        ImageDraw.Draw(image).rectangle((10, 10, 75, 60), fill="#222222", outline="#ff00c8", width=4)
        data = io.BytesIO()
        image.save(data, format="PNG")
        generated = _convert(data.getvalue(), 90, None, "trace", False, .65, 6,
            ink_mode="magenta", preprocessing="closing")
        live = _preview_mask(data.getvalue(), 90, "magenta", "closing", False, "trace")
        self.assertEqual(live["mask_preview_png"], generated["mask_preview_png"])
        self.assertIsNone(live["threshold_used"])
        with self.assertRaises(ValueError):
            _preview_mask(data.getvalue(), 300, "magenta", "closing", False, "trace")

    def test_neutral_sensitivity_preview_matches_conversion(self):
        from studio.app import _preview_mask
        image = Image.new("RGB", (90, 70), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((10, 10, 75, 60), outline="#101010", width=3)
        draw.line((20, 35, 65, 35), fill="#3c2828", width=2)
        data = io.BytesIO()
        image.save(data, format="PNG")
        masks = []
        for sensitivity in (0, 50, 100):
            live = _preview_mask(data.getvalue(), 90, "neutral", "none", False, "trace", neutral_sensitivity=sensitivity)
            result = _convert(data.getvalue(), 90, None, "trace", False, .65, 6, ink_mode="neutral", neutral_sensitivity=sensitivity)
            self.assertEqual(live["mask_preview_png"], result["mask_preview_png"])
            masks.append(live["mask_preview_png"])
        self.assertNotEqual(masks[0], masks[1])
        for value in (-1, 101, True):
            with self.assertRaises(ValueError):
                TraceOptions(neutral_sensitivity=value)

    def test_magenta_sensitivity_preview_matches_conversion(self):
        from studio.app import _preview_mask
        image = Image.new("RGB", (90, 70), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((10, 10, 75, 60), outline="#ff00ff", width=3)
        draw.line((20, 35, 65, 35), fill="#fff0ff", width=2)
        data = io.BytesIO()
        image.save(data, format="PNG")
        masks = []
        for sensitivity in (0, 50, 100):
            live = _preview_mask(data.getvalue(), None, "magenta", "none", False, "trace", magenta_sensitivity=sensitivity)
            result = _convert(data.getvalue(), None, None, "trace", False, .65, 6, ink_mode="magenta", magenta_sensitivity=sensitivity)
            self.assertEqual(live["mask_preview_png"], result["mask_preview_png"])
            masks.append(live["mask_preview_png"])
        self.assertNotEqual(masks[1], masks[2])

    def test_color_canvas_mode_aligns_export_and_zip_without_changing_preview(self):
        image = Image.new("RGB", (160, 100), "white")
        ImageDraw.Draw(image).rectangle((97, 13, 128, 42), fill="#d88a41", outline="black", width=3)
        data = io.BytesIO()
        image.save(data, format="PNG")
        crop = _convert(data.getvalue(), 55, None, "trace", True, .65, 6, filename="test.png", color_canvas="crop")
        full = _convert(data.getvalue(), 55, None, "trace", True, .65, 6, filename="test.png", color_canvas="full")
        self.assertEqual(crop["color_preview_png"], full["color_preview_png"])
        self.assertEqual(crop["files"]["trazos.svg"], full["files"]["trazos.svg"])
        self.assertEqual(crop["files"]["sombras.png"], full["files"]["sombras.png"])
        with Image.open(io.BytesIO(base64.b64decode(full["color_export_png"]))) as color:
            self.assertEqual(color.size, (160, 100))
            self.assertEqual(color.getchannel("A").getbbox(), tuple(full["color_png_bounds"]))
        with Image.open(io.BytesIO(base64.b64decode(crop["color_export_png"]))) as color:
            self.assertEqual(color.size, (160, 100))
            self.assertEqual(crop["color_export_png"], full["color_export_png"])
            self.assertEqual(crop["color_canvas"], "full")
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(full["zip"]))) as archive:
            self.assertEqual(archive.read("test/test-color.png"), base64.b64decode(full["color_export_png"]))
        with self.assertRaises(ValueError):
            _convert(data.getvalue(), 55, None, "trace", False, .65, 6, color_canvas="invalid")

    def test_conversion_exposes_effective_threshold_for_automatic_and_manual_modes(self):
        data = image_bytes()
        automatic = _convert(data, None, None, "trace", False, .65, 6)
        manual = _convert(data, 90, None, "trace", False, .65, 6)
        self.assertTrue(automatic["threshold_automatic"])
        self.assertEqual(automatic["threshold_used"], prepare_image(data, TraceOptions()).threshold)
        self.assertFalse(manual["threshold_automatic"])
        self.assertEqual(manual["threshold_used"], 90)

    def test_color_png_export_and_preview_share_the_full_canvas(self):
        result = _convert(image_bytes(), 55, None, "trace", True, .65, 6, filename="Águila.png")
        self.assertEqual((result["width"], result["height"]), (100, 120))
        self.assertEqual(set(result["files"]), {"trazos.svg", "color.png", "sombras.png"})
        root = ElementTree.fromstring(base64.b64decode(result["files"]["trazos.svg"]["data"]))
        self.assertEqual(root.get("viewBox"), "0 0 100 120")
        with Image.open(io.BytesIO(base64.b64decode(result["files"]["sombras.png"]["data"]))) as image:
            self.assertEqual(image.size, (100, 120))
        with Image.open(io.BytesIO(base64.b64decode(result["color_preview_png"]))) as preview:
            self.assertEqual(base64.b64decode(result["files"]["color.png"]["data"]),
                             base64.b64decode(result["color_preview_png"]))
            with Image.open(io.BytesIO(base64.b64decode(result["color_export_png"]))) as exported:
                bounds = preview.getchannel("A").getbbox()
                self.assertEqual(tuple(result["color_png_bounds"]), bounds)
                self.assertEqual(preview.size, (100, 120))
                self.assertEqual(exported.size, preview.size)
                self.assertEqual(exported.tobytes(), preview.tobytes())
                self.assertEqual(exported.getchannel("A").getbbox(), bounds)
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(result["zip"]))) as archive:
            self.assertEqual(set(archive.namelist()), {f"aguila/aguila-{name}" for name in result["files"]})
            for name in result["files"]:
                expected = result["color_export_png"] if name == "color.png" else result["files"][name]["data"]
                self.assertEqual(archive.read(f"aguila/aguila-{name}"), base64.b64decode(expected))
                self.assertEqual(archive.getinfo(f"aguila/aguila-{name}").compress_type, zipfile.ZIP_DEFLATED)

    def test_package_names_are_safe_and_portable(self):
        for filename, expected in [("../../Julio César.png", "julio-cesar"),
                                   (r"C:\Users\test\Águila.PNG", "aguila"),
                                   ("....png", "imagen"), ("圖.png", "imagen")]:
            self.assertEqual(_package_name(filename), expected)

    def test_asymmetric_color_keeps_its_original_position_in_legacy_preview(self):
        image = Image.new("RGB", (160, 100), "white")
        ImageDraw.Draw(image).rectangle((97, 13, 128, 42), fill="#d88a41", outline="black", width=3)
        data = io.BytesIO()
        image.save(data, format="PNG")
        result = _convert(data.getvalue(), 55, None, "trace", False, .65, 6)
        # Older clients display files["color.png"] directly across the canvas.
        with Image.open(io.BytesIO(base64.b64decode(result["files"]["color.png"]["data"]))) as preview:
            with Image.open(io.BytesIO(base64.b64decode(result["color_export_png"]))) as exported:
                bounds = preview.getchannel("A").getbbox()
                self.assertEqual(preview.size, (160, 100))
                self.assertGreater(bounds[0], 90)
                self.assertEqual(tuple(result["color_png_bounds"]), bounds)
                self.assertEqual(preview.size, exported.size)
                self.assertEqual(preview.tobytes(), exported.tobytes())

    def test_optional_svg_color_formats_are_exported_and_aligned(self):
        for fmt, color_files in (("png", {"color.png"}), ("svg", {"color.svg"}),
                                 ("both", {"color.png", "color.svg"})):
            with self.subTest(fmt=fmt):
                result = _convert(image_bytes(), 55, 2, "trace", False, .65, 6,
                                  outer_width=8, filename="muestra.png", color_format=fmt)
                self.assertEqual(set(result["files"]), {"trazos.svg"} | color_files)
                if "color.svg" in color_files:
                    svg = ElementTree.fromstring(base64.b64decode(result["files"]["color.svg"]["data"]))
                    self.assertEqual(svg.get("viewBox"), "0 0 100 120")
                    self.assertTrue(all(path.get("stroke") == "none" for path in svg))
                updated = _resize_outer(base64.b64decode(result["zip"]), 5)
                with zipfile.ZipFile(io.BytesIO(base64.b64decode(updated["zip"]))) as archive:
                    self.assertEqual(set(archive.namelist()), {f"muestra/muestra-{name}" for name in result["files"]})
                    for name in color_files:
                        expected = result["color_export_png"] if name == "color.png" else result["files"][name]["data"]
                        self.assertEqual(archive.read(f"muestra/muestra-{name}"),
                                         base64.b64decode(expected))
        with self.assertRaises(ValueError):
            _convert(image_bytes(), 55, None, "trace", False, .65, 6, color_format="invalid")

    def test_simplification_is_applied_and_rejects_invalid_values(self):
        detailed = _convert(image_bytes(), 55, None, "trace", False, .65, 6, 0)
        simplified = _convert(image_bytes(), 55, None, "trace", False, .65, 6, 2)
        detailed_svg = base64.b64decode(detailed["files"]["trazos.svg"]["data"])
        simplified_svg = base64.b64decode(simplified["files"]["trazos.svg"]["data"])
        self.assertLess(len(simplified_svg), len(detailed_svg))
        with self.assertRaises(ValueError):
            _convert(image_bytes(), 55, None, "trace", False, .65, 6, -1)

    def test_outer_width_is_applied_to_studio_svg(self):
        result = _convert(image_bytes(), 55, 2, "trace", False, .65, 6, outer_width=8)
        svg = ElementTree.fromstring(base64.b64decode(result["files"]["trazos.svg"]["data"]))
        self.assertTrue(any(path.get("stroke-width") == "8" for path in svg))

    def test_live_width_updates_only_outer_paths_and_export_zip(self):
        result = _convert(image_bytes(), 55, 2, "trace", True, .65, 6, outer_width=8)
        archive = base64.b64decode(result["zip"])
        updated = _resize_outer(archive, 5)
        before = ElementTree.fromstring(base64.b64decode(result["files"]["trazos.svg"]["data"]))
        after_bytes = base64.b64decode(updated["svg"])
        after = ElementTree.fromstring(after_bytes)
        self.assertEqual(len(before), len(after))
        self.assertTrue(any(p.get("data-outline") == "outer" for p in before))
        for original, changed in zip(before, after):
            attrs = dict(original.attrib)
            if attrs.get("data-outline") == "outer":
                attrs["stroke-width"] = "5"
            self.assertEqual(changed.attrib, attrs)
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(updated["zip"]))) as zipped:
            self.assertEqual(zipped.read("imagen/imagen-trazos.svg"), after_bytes)
            for name in ("color.png", "sombras.png"):
                expected = result["color_export_png"] if name == "color.png" else result["files"][name]["data"]
                self.assertEqual(zipped.read(f"imagen/imagen-{name}"), base64.b64decode(expected))
        for invalid in (0, 13, float("nan")):
            with self.assertRaises(ValueError):
                _resize_outer(archive, invalid)

    def test_live_width_rejects_growth_past_canvas_margin(self):
        import zipfile
        data = io.BytesIO()
        svg = (b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
               b'<path data-outline="outer" d="M 3 10 L 20 10" stroke-width="4"/></svg>')
        with zipfile.ZipFile(data, "w") as archive:
            archive.writestr("trazos.svg", svg)
        _resize_outer(data.getvalue(), 6)
        with self.assertRaises(ValueError):
            _resize_outer(data.getvalue(), 6.5)

    def test_optional_shadows_and_invalid_input(self):
        result = _convert(image_bytes(), None, None, "trace", False, .65, 6)
        self.assertEqual(set(result["files"]), {"trazos.svg", "color.png"})
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(result["zip"]))) as archive:
            self.assertEqual(set(archive.namelist()), {"imagen/imagen-trazos.svg", "imagen/imagen-color.png"})
        with self.assertRaises(ConversionError):
            _convert(b"not an image", None, None, "trace", False, .65, 6)

    def test_neutral_ink_excludes_colored_areas_and_keeps_dark_lines(self):
        image = Image.new("RGB", (32, 20), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((2, 2, 9, 17), fill="black")
        draw.rectangle((20, 2, 29, 17), fill="#8c2211")
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        data = stream.getvalue()
        normal = prepare_image(data, TraceOptions(threshold=120))
        neutral = prepare_image(data, TraceOptions(threshold=120, ink_mode="neutral"))
        self.assertTrue(normal.mask[10, 25])
        self.assertFalse(neutral.mask[10, 25])
        self.assertTrue(neutral.mask[10, 5])

    def test_shared_preparation_preserves_independent_color_and_shadow_outputs(self):
        data = image_bytes()
        result = _convert(data, 55, None, "trace", True, .65, 6)
        color = convert_image(data, TraceOptions(layer="colors", color_format="png"))
        shade = convert_image(data, TraceOptions(threshold=55, shadows_only=True, shadow_format="png"))
        self.assertEqual(base64.b64decode(result["color_preview_png"]), color.png)
        self.assertEqual(base64.b64decode(result["files"]["sombras.png"]["data"]), shade.png)

    def test_dark_texture_option_affects_strokes_but_not_color(self):
        image = Image.new('RGB', (180, 140), 'white')
        ImageDraw.Draw(image).rectangle((30, 25, 150, 115), fill='#2d2d2d', outline='black', width=4)
        stream = io.BytesIO()
        image.save(stream, format='PNG')
        data = stream.getvalue()
        normal = _convert(data, 55, None, 'trace', False, .65, 6)
        filtered = _convert(data, 55, None, 'trace', False, .65, 6, suppress_dark_texture=True)
        self.assertEqual(normal['files']['color.png']['data'], filtered['files']['color.png']['data'])
        self.assertNotEqual(normal['files']['trazos.svg']['data'], filtered['files']['trazos.svg']['data'])
        self.assertIn('Dark fill texture was suppressed; interior details may be lost.', filtered['warnings'])

    def test_preprocessing_changes_only_stroke_layer(self):
        normal = _convert(image_bytes(), 55, None, 'trace', True, .65, 6)
        filtered = _convert(image_bytes(), 55, None, 'trace', True, .65, 6, preprocessing='median')
        self.assertEqual(normal['files']['color.png'], filtered['files']['color.png'])
        self.assertEqual(normal['files']['sombras.png'], filtered['files']['sombras.png'])
        self.assertIn('Experimental stroke preprocessing may add or remove details; inspect the result.', filtered['warnings'])

    def test_background_job_returns_and_releases_result(self):
        upload = UploadFile(filename="sample.png", file=io.BytesIO(image_bytes()))
        created = asyncio.run(create_job(upload, 55, None, "trace", False, .65, 6, .65, "all", 8, "both", True, "median"))
        deadline = monotonic() + 10
        while monotonic() < deadline:
            job = job_status(created["id"])
            if job["status"] != "running":
                break
            sleep(.02)
        self.assertEqual(job["status"], "completed", job)
        self.assertEqual(set(job["result"]["files"]), {"trazos.svg", "color.png", "color.svg"})
        self.assertEqual(job["result"]["package_name"], "sample")
        self.assertIn('Experimental stroke preprocessing may add or remove details; inspect the result.', job["result"]["warnings"])
        svg = ElementTree.fromstring(base64.b64decode(job["result"]["files"]["trazos.svg"]["data"]))
        self.assertTrue(any(path.get("stroke-width") == "8" for path in svg))
        self.assertEqual(cancel_job(created["id"]), {"ok": True})

    def test_cancellation_prevents_publishing_result(self):
        job_id = "cancel-test"
        cancelled = Event()
        cancelled.set()
        JOBS[job_id] = dict(status="running", stage="tracing", count=None,
                            cancel=cancelled, updated=monotonic())

        def simulated_conversion(data, progress):
            progress("ordering", 1500)
            return {"unexpected": "result"}

        try:
            with patch("studio.app._convert", simulated_conversion):
                _run_job(job_id, b"image", {})
            self.assertEqual(job_status(job_id)["status"], "cancelled")
            self.assertNotIn("result", job_status(job_id))
        finally:
            JOBS.pop(job_id, None)


if __name__ == "__main__":
    unittest.main()
