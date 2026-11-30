import io
import unittest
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
