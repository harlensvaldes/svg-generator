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
    def test_width_order_groups_thick_before_fine_and_keeps_geometry(self):
        from svg_generator.ordering import order_width_strokes
        strokes = [Stroke(((10, 10), (110, 10)), 2, "#000000", identifier="fine"),
                   Stroke(((10, 30), (110, 30)), 10, "#000000", identifier="thick"),
                   Stroke(((10, 20), (110, 20)), 5, "#000000", identifier="medium"),
                   Stroke(((130, 30), (230, 30)), 9, "#000000", identifier="thick2")]
        ordered, _ = order_width_strokes(strokes)
        self.assertEqual({s.identifier for s in ordered[:2]}, {"thick", "thick2"})
        self.assertEqual([s.identifier for s in ordered[2:]], ["medium", "fine"])
        for stroke in ordered:
            original = next(s for s in strokes if s.identifier == stroke.identifier)
            self.assertIn(stroke.points, (original.points, tuple(reversed(original.points))))
        self.assertEqual(order_width_strokes([]), ([], 0.0))
        self.assertEqual(order_width_strokes(strokes), order_width_strokes(strokes))

    def test_width_order_defers_short_thick_details_and_keeps_every_path(self):
        from svg_generator.ordering import order_width_strokes
        strokes = [Stroke(((0, 0), (3, 0)), 12, "#000000", identifier="dot"),
                   Stroke(((0, 40), (120, 40)), 10, "#000000", identifier="outline"),
                   Stroke(((0, 80), (120, 80)), 2, "#000000", identifier="fine-long"),
                   Stroke(((5, 0), (9, 0)), 2, "#000000", identifier="fine-detail")]
        ordered, _ = order_width_strokes(strokes)
        self.assertEqual([s.identifier for s in ordered[:2]], ["outline", "fine-long"])
        self.assertEqual({s.identifier for s in ordered[2:]}, {"dot", "fine-detail"})
        self.assertEqual(len(ordered), len(strokes))
        for stroke in ordered:
            original = next(s for s in strokes if s.identifier == stroke.identifier)
            self.assertIn(stroke.points, (original.points, tuple(reversed(original.points))))

    def test_width_order_defers_short_details_even_at_uniform_width_and_scale(self):
        from svg_generator.ordering import order_width_strokes
        for factor in (1, 4):
            strokes = [Stroke(((0, 0), (2 * factor, 0)), 4 * factor, "#000000", identifier="short"),
                       Stroke(((0, 30 * factor), (80 * factor, 30 * factor)), 4 * factor, "#000000", identifier="long")]
            ordered, _ = order_width_strokes(strokes)
            self.assertEqual([s.identifier for s in ordered], ["long", "short"])

    def test_width_order_uses_original_estimates_when_output_width_is_fixed(self):
        from svg_generator import TraceOptions
        image = Image.new("RGB", (120, 90), "white")
        draw = ImageDraw.Draw(image)
        draw.line((15, 15, 95, 15), fill="black", width=3)
        draw.line((15, 65, 95, 65), fill="black", width=13)
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        result = convert_image(stream.getvalue(), TraceOptions(threshold=90, stroke_width=4, stroke_order="width"))
        baseline = convert_image(stream.getvalue(), TraceOptions(threshold=90, stroke_width=4))
        self.assertEqual(len(result.strokes), 2)
        self.assertTrue(all(s.width == 4 for s in result.strokes))
        self.assertGreater(result.strokes[0].start[1], result.strokes[1].start[1])
        canonical = lambda strokes: {min(s.points, tuple(reversed(s.points))) for s in strokes}
        self.assertEqual(canonical(result.strokes), canonical(baseline.strokes))
        self.assertLess(result.svg.index('stroke-0001'), result.svg.index('stroke-0002'))
        self.assertEqual(result.report['options']['stroke_order'], 'width')

    def test_width_order_equal_widths_uses_existing_proximity_order(self):
        from svg_generator.ordering import order_strokes, order_width_strokes
        strokes = [Stroke(((x, 10), (x + 5, 10)), 4, "#000000") for x in (40, 10, 80)]
        self.assertEqual(order_width_strokes(strokes), order_strokes(strokes))

    def test_standing_order_keeps_geometry_and_prioritizes_vertical_zones(self):
        from svg_generator.ordering import order_standing_strokes
        strokes = [Stroke(((0, 88), (10, 90)), 2, "#000000", identifier="feet"),
                   Stroke(((0, 8), (10, 10)), 2, "#000000", identifier="head"),
                   Stroke(((0, 47), (10, 50)), 2, "#000000", identifier="torso")]
        ordered, _ = order_standing_strokes(strokes)
        self.assertEqual([s.identifier for s in ordered], ["head", "torso", "feet"])
        for stroke in ordered:
            original = next(s for s in strokes if s.identifier == stroke.identifier)
            self.assertIn(stroke.points, (original.points, tuple(reversed(original.points))))
        self.assertEqual(order_standing_strokes([]), ([], 0.0))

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

    def test_spatial_order_matches_brute_force_with_loops_and_ties(self):
        import random
        from dataclasses import replace
        from math import dist
        from svg_generator.ordering import _nearest_order, _raster_key

        rng = random.Random(123)
        for _ in range(80):
            strokes = []
            for i in range(rng.randint(2, 20)):
                points = tuple((rng.randrange(6), rng.randrange(6)) for _ in range(rng.randrange(2, 6)))
                closed = rng.randrange(3) == 0
                if closed:
                    points += (points[0],)
                strokes.append(Stroke(points, 1, "#000000", closed=closed, identifier=str(i)))
            baseline = sorted(strokes, key=_raster_key)
            origin = (rng.randrange(6), rng.randrange(6))
            current, remaining, expected = origin, list(enumerate(baseline)), []
            while remaining:
                choices = []
                for slot, (original_index, stroke) in enumerate(remaining):
                    if stroke.closed:
                        ring = stroke.points[:-1]
                        index = min(range(len(ring)), key=lambda i: (dist(current, ring[i]), ring[i], i))
                        choices.append((dist(current, ring[index]), original_index, index, slot, False))
                    else:
                        choices.extend((dist(current, p), original_index, 0, slot, reverse)
                                       for p, reverse in ((stroke.start, False), (stroke.end, True)))
                _, _, index, slot, reverse = min(choices)
                _, stroke = remaining.pop(slot)
                if stroke.closed and index:
                    ring = stroke.points[:-1]
                    rotated = ring[index:] + ring[:index]
                    stroke = replace(stroke, points=rotated + (rotated[0],))
                elif reverse:
                    stroke = replace(stroke, points=tuple(reversed(stroke.points)))
                expected.append(stroke)
                current = stroke.end
            self.assertEqual(_nearest_order(baseline, origin), expected)

    def test_interior_start_can_reduce_the_largest_jump(self):
        from math import dist
        from svg_generator.ordering import _nearest_order, _raster_key, order_strokes

        pairs = [((65, 33), (34, 9)), ((6, 37), (77, 93)), ((91, 83), (57, 15)),
                 ((59, 42), (28, 90)), ((65, 39), (97, 64)), ((77, 72), (17, 71)),
                 ((26, 49), (63, 6))]
        strokes = [Stroke(pair, 1, "#000000", identifier=str(i)) for i, pair in enumerate(pairs)]
        baseline = sorted(strokes, key=_raster_key)
        endpoints = [p for s in baseline for p in (s.start, s.end)]
        keys = (lambda p: (p[1], p[0]), lambda p: (p[1], -p[0]),
                lambda p: (-p[1], p[0]), lambda p: (-p[1], -p[0]),
                lambda p: (p[0], p[1]), lambda p: (-p[0], p[1]))
        largest = lambda seq: max(dist(a.end, b.start) for a, b in zip(seq, seq[1:]))
        old_best = min(largest(_nearest_order(baseline, min(endpoints, key=key))) for key in keys)
        result, _ = order_strokes(strokes)
        self.assertLess(largest(result), old_best)
        self.assertEqual({s.identifier for s in result}, {s.identifier for s in strokes})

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

    def test_cli_accepts_width_order(self):
        with tempfile.TemporaryDirectory() as folder:
            source = self.make_input(folder)
            output, report = Path(folder) / "output.svg", Path(folder) / "report.json"
            run = self.run_cli(source, "--output", output, "--report", report, "--stroke-order", "width")
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(json.loads(report.read_text(encoding="utf-8"))["options"]["stroke_order"], "width")

    def test_cli_dark_texture_option_and_layer_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'gray.png'
            image = Image.new('RGB', (180, 140), 'white')
            ImageDraw.Draw(image).rectangle((30, 25, 150, 115), fill='#2d2d2d', outline='black', width=4)
            image.save(source)
            output, report = Path(folder) / 'out.svg', Path(folder) / 'report.json'
            run = self.run_cli(source, '-o', output, '--threshold', '55', '--suppress-dark-texture', '--report', report)
            self.assertEqual(run.returncode, 0, run.stderr)
            data = json.loads(report.read_text(encoding='utf8'))
            self.assertTrue(data['dark_texture']['enabled'])
            self.assertGreater(data['dark_texture']['removed_ink_pixels'], 0)
            invalid = self.run_cli(source, '-o', Path(folder) / 'color.png', '--layer', 'colors', '--suppress-dark-texture')
            self.assertNotEqual(invalid.returncode, 0)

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
