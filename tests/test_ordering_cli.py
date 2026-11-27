import importlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stderr

from PIL import Image, ImageDraw

from svg_generator import Stroke, convert_image


class OrderingAndCliTests(unittest.TestCase):
    def test_nearest_endpoint_is_chosen_without_changing_geometry(self):
        try:
            order_strokes = importlib.import_module("svg_generator.ordering").order_strokes
        except ModuleNotFoundError:
            self.fail("Stroke ordering is not implemented yet")
        strokes = [Stroke(((10, 10), (20, 10)), 3, "#000000"),
                   Stroke(((90, 10), (80, 10)), 3, "#000000"),
                   Stroke(((40, 10), (30, 10)), 3, "#000000")]
        ordered, baseline = order_strokes(strokes)
        self.assertEqual([stroke.start for stroke in ordered], [(10, 10), (30, 10), (80, 10)])
        self.assertEqual([stroke.end for stroke in ordered], [(20, 10), (40, 10), (90, 10)])
        self.assertGreaterEqual(baseline, 50)

    def test_same_input_produces_identical_svg_and_better_order(self):
        image = Image.new("RGB", (100, 100), "white")
        draw = ImageDraw.Draw(image)
        for line in ((10, 10, 30, 10), (80, 30, 60, 30), (10, 80, 30, 80)):
            draw.line(line, fill="black", width=3)
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        a, b = convert_image(stream.getvalue()), convert_image(stream.getvalue())
        self.assertEqual(a.svg, b.svg)
        self.assertIn("baseline_pen_up_distance", a.report)
        self.assertLessEqual(a.report["pen_up_distance"], a.report["baseline_pen_up_distance"] + 0.001)

    def test_multiple_starting_edges_reduce_longest_jump_with_nearest_choices(self):
        from math import dist
        from svg_generator.ordering import _nearest_order, _raster_key, order_strokes

        pairs = [((52, 66), (69, 89)), ((14, 22), (48, 28)),
                 ((37, 3), (28, 14)), ((72, 1), (12, 20)),
                 ((99, 65), (88, 38)), ((88, 81), (48, 75)),
                 ((51, 98), (88, 85))]
        strokes = [Stroke(pair, 1, "#000000", identifier=str(i)) for i, pair in enumerate(pairs)]
        baseline = sorted(strokes, key=_raster_key)
        origin = min((p for s in strokes for p in (s.start, s.end)), key=lambda p: (p[1], p[0]))
        old = _nearest_order(baseline, origin)
        ordered, _ = order_strokes(strokes)
        longest = lambda seq: max(dist(a.end, b.start) for a, b in zip(seq, seq[1:]))
        self.assertLess(longest(ordered), longest(old))
        self.assertEqual({s.identifier for s in ordered}, {s.identifier for s in strokes})
        remaining = {s.identifier: s for s in strokes}
        previous = None
        for stroke in ordered:
            original = remaining.pop(stroke.identifier)
            self.assertIn(stroke.points, (original.points, tuple(reversed(original.points))))
            if previous is not None:
                choices = [dist(previous.end, p) for s in (original, *remaining.values())
                           for p in (s.start, s.end)]
                self.assertAlmostEqual(dist(previous.end, stroke.start), min(choices))
            previous = stroke

    def make_input(self, folder):
        path = Path(folder) / "input.png"
        image = Image.new("RGB", (40, 40), "white")
        ImageDraw.Draw(image).line((5, 20, 35, 20), fill="black", width=3)
        image.save(path)
        return path

    def run_cli(self, *arguments):
        return subprocess.run([sys.executable, "-m", "svg_generator", *map(str, arguments)],
                              capture_output=True, text=True, timeout=30)

    def test_cli_writes_svg_and_json_report(self):
        with tempfile.TemporaryDirectory() as folder:
            source = self.make_input(folder)
            output, report = Path(folder) / "output.svg", Path(folder) / "report.json"
            run = self.run_cli(source, "--output", output, "--report", report)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn('fill="none"', output.read_text(encoding="utf-8"))
            self.assertEqual(json.loads(report.read_text(encoding="utf-8"))["path_count"], 1)

    def test_cli_rejects_bad_input_without_creating_output(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "bad.png"
            source.write_bytes(b"bad image")
            output = Path(folder) / "out.svg"
            run = self.run_cli(source, "--output", output)
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(output.exists())

    def test_cli_rejects_input_and_report_collisions(self):
        with tempfile.TemporaryDirectory() as folder:
            source = self.make_input(folder)
            original = source.read_bytes()
            run = self.run_cli(source, "--output", source)
            self.assertNotEqual(run.returncode, 0)
            self.assertEqual(source.read_bytes(), original)
            output = Path(folder) / "out.svg"
            run = self.run_cli(source, "--output", output, "--report", source)
            self.assertNotEqual(run.returncode, 0)
            self.assertEqual(source.read_bytes(), original)
            self.assertFalse(output.exists())
            run = self.run_cli(source, "--output", output, "--report", output)
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(output.exists())

    def test_report_failure_preserves_existing_svg(self):
        with tempfile.TemporaryDirectory() as folder:
            source = self.make_input(folder)
            output = Path(folder) / "old.svg"
            output.write_text("previous SVG content", encoding="utf-8")
            run = self.run_cli(source, "--output", output, "--report", Path(folder))
            self.assertNotEqual(run.returncode, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "previous SVG content")

    def test_failed_second_replace_restores_both_previous_files(self):
        from svg_generator.__main__ import main
        import os
        real_replace = os.replace
        with tempfile.TemporaryDirectory() as folder:
            source = self.make_input(folder)
            output, report = Path(folder) / "old.svg", Path(folder) / "old.json"
            output.write_text("old svg", encoding="utf-8")
            report.write_text("old report", encoding="utf-8")
            failed = False

            def replace_with_one_failure(src, dst):
                nonlocal failed
                if Path(dst) == report and not failed:
                    failed = True
                    raise OSError("simulated report destination failure after SVG replacement")
                return real_replace(src, dst)

            with patch("svg_generator.__main__.os.replace", side_effect=replace_with_one_failure), redirect_stderr(io.StringIO()):
                code = main([str(source), "--output", str(output), "--report", str(report)])
            self.assertNotEqual(code, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "old svg")
            self.assertEqual(report.read_text(encoding="utf-8"), "old report")


if __name__ == "__main__":
    unittest.main()
