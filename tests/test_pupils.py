"""Circular pupil reconstruction, white highlights and conservative selection."""

import io
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch

from PIL import Image, ImageDraw

from svg_generator import TraceOptions, convert_image
from svg_generator import pupils as pupil_module


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def eyes():
    image = Image.new("RGB", (200, 120), "white")
    draw = ImageDraw.Draw(image)
    draw.ellipse((20,25,85,100), outline="black", width=2)
    draw.ellipse((110,30,170,95), outline="black", width=2)
    draw.ellipse((44,49,62,73), fill="black")
    draw.ellipse((47,52,51,56), fill="white")
    draw.ellipse((130,50,145,71), fill="black")
    draw.ellipse((132,53,135,56), fill="white")
    draw.ellipse((90,105,102,117), outline="black", width=2)
    draw.ellipse((180,5,186,11), fill="black")
    return image


class PupilTests(unittest.TestCase):
    def test_detects_two_synthetic_pupils_and_preserves_white_highlights(self):
        result = convert_image(png(eyes()), TraceOptions(pupils="circles"))
        self.assertEqual(result.report["pupils"]["count"], 2)
        self.assertEqual(result.report["pupils"]["highlight_count"], 2)
        discs = [s for s in result.strokes if s.identifier.startswith("pupil-")]
        self.assertEqual(len(discs), 4)
        for black, white in zip(discs[::2],discs[1::2]):
            self.assertEqual(black.color, "#000000")
            self.assertEqual(white.color, "#ffffff")
            self.assertIsNotNone(black.circle)
            self.assertIsNotNone(white.circle)
            cx, cy, r = black.circle
            hx, hy, hr = white.circle
            self.assertLess(hx,cx)
            self.assertLess(hy,cy)
            self.assertLess(math.dist((cx,cy),(hx,hy)) + 2*hr, 2*r)
            self.assertAlmostEqual(black.width,2*r)
            self.assertAlmostEqual(black.length,2*math.pi*r)

    def test_real_small_pupil_has_circular_disc_and_correctly_positioned_glint(self):
        data = Path("tests/fixtures/pupils-small.png").read_bytes()
        result = convert_image(data, TraceOptions(pupils="circles"))
        self.assertEqual(result.report["pupils"]["count"], 2)
        self.assertEqual(result.report["pupils"]["highlight_count"], 2)
        black = [s for s in result.strokes if s.identifier.startswith("pupil-") and s.color != "#ffffff"]
        black.sort(key=lambda s:s.circle[0])
        for stroke, (cx,cy) in zip(black,[(82.5,52),(121.5,52.5)]):
            self.assertLess(math.dist(stroke.circle[:2],(cx,cy)),2)
            self.assertGreater(stroke.width,5)
        paths = list(ET.fromstring(result.svg))
        discs = [p for p in paths if p.get("id", "").startswith("pupil-")]
        self.assertEqual(len(discs),4)
        for path in discs:
            self.assertEqual(path.get("fill"),"none")
            self.assertEqual(path.get("d").count("M"),1)
            self.assertEqual(path.get("d").count("A"),2)

    def test_dots_and_button_rings_without_eye_context_are_unchanged(self):
        image = Image.new("RGB", (200,120), "white")
        draw = ImageDraw.Draw(image)
        draw.ellipse((20,20,32,32), fill="black")
        draw.ellipse((55,20,67,32), fill="black")
        draw.ellipse((95,20,120,45), outline="black", width=3)
        data = png(image)
        base = convert_image(data)
        result = convert_image(data,TraceOptions(pupils="circles"))
        self.assertEqual(result.report["pupils"]["count"],0)
        self.assertEqual(result.svg,base.svg)

    def test_button_with_small_central_hole_inside_bounded_white_region_is_not_a_pupil(self):
        image = Image.new("RGB",(100,100),"white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((15,15,65,65),outline="black",width=2)
        draw.ellipse((35,35,45,45),fill="black")
        draw.ellipse((39,39,41,41),fill="white")
        result = convert_image(png(image),TraceOptions(pupils="circles"))
        self.assertEqual(result.report["pupils"]["count"],0)

    def test_open_eye_is_supported_by_neighbor_but_nearby_dot_is_not(self):
        image = eyes()
        draw = ImageDraw.Draw(image)
        draw.rectangle((165,51,174,75),fill="white")
        draw.ellipse((185,55,197,67),fill="black")
        result = convert_image(png(image),TraceOptions(pupils="circles"))
        self.assertEqual(result.report["pupils"]["count"],2)

    def test_square_enclosure_beside_eye_does_not_turn_its_pip_into_a_pupil(self):
        image = Image.new("RGB",(220,120),"white")
        draw = ImageDraw.Draw(image)
        draw.ellipse((30,30,90,95),outline="black",width=2)
        draw.ellipse((50,50,68,74),fill="black")
        draw.ellipse((53,53,57,57),fill="white")
        draw.rectangle((105,30,171,95),outline="black",width=2)
        draw.ellipse((125,52,144,71),fill="black")
        result = convert_image(png(image),TraceOptions(pupils="circles"))
        self.assertEqual(result.report["pupils"]["count"],1)

    def test_fragmented_input_limits_analysis_even_when_no_candidates_are_accepted(self):
        image = Image.new("RGB",(150,150),"white")
        draw = ImageDraw.Draw(image)
        for y in range(5,140,10):
            for x in range(5,140,10):
                draw.rectangle((x,y,x+5,y+5),fill="black")
        with patch.object(pupil_module,"MAX_CANDIDATES",12):
            result = convert_image(png(image),TraceOptions(pupils="circles"))
        stats = result.report["pupils"]
        self.assertTrue(stats["truncated"])
        self.assertGreater(stats["component_count"],12)
        self.assertLessEqual(stats["analyzed_component_count"],12)
        self.assertTrue(any("limit" in warning.lower() for warning in result.warnings))

    def test_fragmented_white_regions_skip_detection_with_a_warning(self):
        image = Image.new("RGB",(100,100),"white")
        draw = ImageDraw.Draw(image)
        for y in range(5,90,10):
            for x in range(5,90,10):
                draw.rectangle((x,y,x+6,y+6),fill="black")
                draw.point((x+3,y+3),fill="white")
        with patch.object(pupil_module,"MAX_WHITE_COMPONENTS",12,create=True):
            result = convert_image(png(image),TraceOptions(pupils="circles"))
        stats = result.report["pupils"]
        self.assertTrue(stats["truncated"])
        self.assertEqual(stats["analyzed_component_count"],0)
        self.assertEqual(stats["count"],0)
        self.assertTrue(any("white" in warning.lower() for warning in result.warnings))

    def test_combined_shadow_pass_cannot_paint_over_white_glints(self):
        image = eyes().resize((600,360),Image.Resampling.NEAREST)
        result = convert_image(png(image),TraceOptions(pupils="circles",shadows=True))
        self.assertTrue(result.shadow_strokes)
        for white_index,white in enumerate(result.strokes):
            if white.circle is None or white.color != "#ffffff":
                continue
            hx,hy,r = white.circle
            for shadow_index,shadow in enumerate(result.strokes):
                if not shadow.identifier.startswith("shadow-"):
                    continue
                ax,ay = shadow.start
                bx,by = shadow.end
                dx,dy = bx-ax,by-ay
                t = max(0,min(1,((hx-ax)*dx+(hy-ay)*dy)/(dx*dx+dy*dy)))
                distance = math.hypot(hx-ax-t*dx,hy-ay-t*dy)
                if distance < 2*r+shadow.width/2:
                    self.assertLess(shadow_index,white_index)

    def test_pupil_option_does_not_change_shadow_only_output(self):
        data = png(eyes())
        base = convert_image(data,TraceOptions(shadows_only=True))
        result = convert_image(data,TraceOptions(shadows_only=True,pupils="circles"))
        self.assertEqual(result.svg,base.svg)
        self.assertEqual(result.shadow_strokes,base.shadow_strokes)
        self.assertEqual(result.report["drawing_path_count"],0)

    def test_cli_exports_circles_and_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output, report = root/"eyes.png",root/"eyes.svg",root/"eyes.json"
            source.write_bytes(png(eyes()))
            result = subprocess.run([sys.executable,"-m","svg_generator",str(source),"-o",str(output),
                                     "--pupils","circles","--report",str(report)],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(report.read_text(encoding="utf-8"))["pupils"]["count"],2)
            self.assertIn(" A ",output.read_text(encoding="utf-8"))

    def test_invalid_pupil_mode_is_rejected(self):
        for value in (True,None,"auto","square"):
            with self.subTest(value=value),self.assertRaises(ValueError):
                TraceOptions(pupils=value)


if __name__ == "__main__":
    unittest.main()
