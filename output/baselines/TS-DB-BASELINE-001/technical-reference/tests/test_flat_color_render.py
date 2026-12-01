import io
import re
import unittest
from dataclasses import replace
from xml.etree import ElementTree
import numpy as np
from PIL import Image, ImageDraw
from svg_generator.flat_color import RegionDecision, analyze_flat_color, render_flat_color, validate_flat_color
from svg_generator.flat_color_regions import RegionOptions
from svg_generator.flat_color_reference import ReferenceOptions


def data(image):
    out=io.BytesIO(); image.save(out,format='PNG'); return out.getvalue()


def proposal():
    sketch=Image.new('RGB',(80,50),'white'); draw=ImageDraw.Draw(sketch)
    draw.rectangle((4,4,34,44),outline='#ff00ff',width=2);draw.rectangle((44,4,74,44),outline='#ff00ff',width=2)
    sketch.putpixel((8,8),(255,240,255))
    ref=Image.new('RGB',(80,50),'white');draw=ImageDraw.Draw(ref)
    draw.rectangle((4,4,34,44),fill='red',outline='black',width=2);draw.rectangle((44,4,74,44),fill='blue',outline='black',width=2)
    return analyze_flat_color(data(sketch),data(ref),RegionOptions(),ReferenceOptions())


class FlatRenderTests(unittest.TestCase):
    def test_isolated_near_white_speckles_are_filled_and_ink_fringe_preserved(self):
        sketch = Image.new('RGB',(50,50),'white'); draw = ImageDraw.Draw(sketch)
        draw.rectangle((4,4,45,45),outline='#ff00ff',width=2)
        sketch.putpixel((20,20),(254,253,254))
        sketch.putpixel((6,20),(254,253,254))
        sketch.putpixel((25,25),(255,240,255))
        ref = Image.new('RGB',(50,50),'red')
        p = analyze_flat_color(data(sketch),data(ref),RegionOptions(),ReferenceOptions())
        result = render_flat_color(p,[RegionDecision('r000001','#123456','confirmed')],expected_proposal_hash=p.proposal_hash)
        pixels = np.asarray(Image.open(io.BytesIO(result.composite_png)).convert('RGBA'))
        self.assertEqual(tuple(pixels[20,20]),(18,52,86,255))
        self.assertEqual(tuple(pixels[20,6]),(254,253,254,255))
        self.assertEqual(tuple(pixels[25,25]),(255,240,255,255))
        self.assertEqual(result.report['protected_pixels_changed'],0)

    def test_composition_preserves_protected_pixels_and_writes_only_allowed(self):
        p=proposal(); decisions=[RegionDecision('r000001','#123456','confirmed'),RegionDecision('r000002',None,'locked')]
        result=render_flat_color(p,decisions,expected_proposal_hash=p.proposal_hash)
        rgba=np.asarray(Image.open(io.BytesIO(result.composite_png)).convert('RGBA')); fills=np.asarray(Image.open(io.BytesIO(result.fills_png)).convert('RGBA'))
        np.testing.assert_array_equal(rgba[p.regions.protected],p.regions.source_rgba[p.regions.protected])
        self.assertEqual(tuple(rgba[10,10]),(18,52,86,255));self.assertEqual(tuple(rgba[10,50]),(255,255,255,255))
        self.assertTrue(np.all(fills[p.regions.labels!=1,3]==0));self.assertEqual(result.report['protected_pixels_changed'],0)
        self.assertIn(b'stroke="none"',result.fills_svg)

    def test_rejects_stale_incomplete_duplicate_and_unknown_decisions(self):
        p=proposal();valid=[RegionDecision('r000001','#112233','confirmed'),RegionDecision('r000002',None,'locked')]
        with self.assertRaises(ValueError):render_flat_color(p,valid,expected_proposal_hash='wrong')
        for decisions in (valid[:1],[valid[0],valid[0]],[valid[0],RegionDecision('r999999','#ffffff','confirmed')],[valid[0],RegionDecision('r000002',None,'review')]):
            with self.subTest(decisions=decisions),self.assertRaises(ValueError):render_flat_color(p,decisions,expected_proposal_hash=p.proposal_hash)

    def test_validator_rejects_corrupted_protected_pixel(self):
        p=proposal();decisions=[RegionDecision(x.id,'#ffffff','confirmed') for x in p.regions.regions]
        rgba=p.regions.source_rgba.copy();fills=np.zeros_like(rgba);rgba[4,4]=[0,0,0,255]
        with self.assertRaises(ValueError):validate_flat_color(p.regions,decisions,rgba,fills)

    def test_single_pixel_region_is_present_in_svg(self):
        sketch=Image.new('RGB',(12,12),'white'); draw=ImageDraw.Draw(sketch);draw.rectangle((3,3,5,5),outline='#ff00ff')
        p=analyze_flat_color(data(sketch),data(sketch),RegionOptions(),ReferenceOptions());decisions=[RegionDecision('r000001','#ff0000','confirmed')]
        result=render_flat_color(p,decisions,expected_proposal_hash=p.proposal_hash)
        self.assertIn(b'M 4 4 L 5 4 L 5 5 L 4 5 Z',result.fills_svg)

    def test_outside_allowed_and_nonflat_results_are_rejected(self):
        p=proposal();decisions=[RegionDecision('r000001','#123456','confirmed'),RegionDecision('r000002',None,'locked')]
        result=render_flat_color(p,decisions,expected_proposal_hash=p.proposal_hash)
        rgba=np.array(Image.open(io.BytesIO(result.composite_png)).convert('RGBA')); fills=np.array(Image.open(io.BytesIO(result.fills_png)).convert('RGBA'))
        rgba[0,0]=[0,0,0,255]
        with self.assertRaises(ValueError):validate_flat_color(p.regions,decisions,rgba,fills)
        rgba=np.array(Image.open(io.BytesIO(result.composite_png)).convert('RGBA'));fills[10,10]=[0,0,0,255]
        with self.assertRaises(ValueError):validate_flat_color(p.regions,decisions,rgba,fills)

    def test_repeated_output_hash_and_buffers_match(self):
        p=proposal(); decisions=[RegionDecision(r.id,'#ffffff','confirmed') for r in p.regions.regions]
        first=render_flat_color(p,decisions,expected_proposal_hash=p.proposal_hash); second=render_flat_color(p,decisions,expected_proposal_hash=p.proposal_hash)
        self.assertEqual(first.result_hash,second.result_hash);self.assertEqual(first.composite_png,second.composite_png);self.assertEqual(first.fills_svg,second.fills_svg)

    def test_svg_matches_fill_pixels_with_holes_black_and_white(self):
        p = proposal()
        result = render_flat_color(p, [RegionDecision('r000001','#000000','confirmed'),RegionDecision('r000002','#ffffff','confirmed')], expected_proposal_hash=p.proposal_hash)
        expected = np.array(Image.open(io.BytesIO(result.fills_png)).convert('RGBA'))
        reconstructed = np.zeros_like(expected)
        root = ElementTree.fromstring(result.fills_svg)
        self.assertEqual(root.attrib['viewBox'], '0 0 80 50')
        for path in root:
            rgb = [int(path.attrib['fill'][i:i+2],16) for i in (1,3,5)]
            commands = re.findall(r'M (\d+) (\d+) L (\d+) (\d+) L (\d+) (\d+) L (\d+) (\d+) Z',path.attrib['d'])
            self.assertTrue(commands)
            for command in commands:
                x,y,right,top,right2,bottom,left,bottom2 = map(int,command)
                self.assertEqual((top,right2,left,bottom2),(y,right,x,bottom))
                self.assertTrue(np.all(reconstructed[y:bottom,x:right,3] == 0))
                reconstructed[y:bottom,x:right] = rgb + [255]
        np.testing.assert_array_equal(reconstructed,expected)

    def test_validator_recomputes_white_permission_from_original(self):
        p = proposal(); region = p.regions
        source = region.source_rgba.copy(); source[10,10] = (230,230,230,255)
        corrupt = replace(region, source_rgba=source)
        decisions = [RegionDecision(r.id,'#123456','confirmed') for r in region.regions]
        composite = source.copy(); fills = np.zeros_like(source)
        composite[region.editable] = (18,52,86,255); fills[region.editable] = (18,52,86,255)
        with self.assertRaisesRegex(ValueError,'outside'):
            validate_flat_color(corrupt,decisions,composite,fills)

    def test_noneditable_region_requires_lock_and_report_is_reproducible(self):
        sketch = Image.new('RGB',(16,16),'white'); ImageDraw.Draw(sketch).rectangle((2,2,13,13),fill='black',outline='#ff00ff')
        p = analyze_flat_color(data(sketch),data(sketch),RegionOptions(),ReferenceOptions())
        with self.assertRaisesRegex(ValueError,'must be locked'):
            render_flat_color(p,[RegionDecision('r000001','#ffffff','confirmed')],expected_proposal_hash=p.proposal_hash)
        result = render_flat_color(p,[RegionDecision('r000001',None,'locked')],expected_proposal_hash=p.proposal_hash)
        rgba = np.array(Image.open(io.BytesIO(result.composite_png)).convert('RGBA'))
        np.testing.assert_array_equal(rgba,p.regions.source_rgba)
        self.assertEqual(result.report['decisions'],[{'region_id':'r000001','color':None,'status':'locked'}])
        self.assertEqual(result.report['configuration']['white_minimum'],240)
        self.assertEqual(result.report['result_hash'],result.result_hash)

    def test_decision_order_and_hex_case_do_not_change_result(self):
        p = proposal()
        decisions = [RegionDecision('r000001','#aabbcc','confirmed'),RegionDecision('r000002',None,'locked')]
        a = render_flat_color(p,decisions,expected_proposal_hash=p.proposal_hash)
        b = render_flat_color(p,[decisions[1],replace(decisions[0],color='#AABBCC')],expected_proposal_hash=p.proposal_hash)
        self.assertEqual(a.result_hash,b.result_hash)
