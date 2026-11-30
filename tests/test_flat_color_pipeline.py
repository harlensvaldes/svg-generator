"""Check that an applied source remains compatible with existing conversion."""
import io
import base64
import unittest
import numpy as np
from PIL import Image, ImageDraw
from svg_generator.flat_color import *
from studio.app import _convert, _preview_mask, _processing_image
from svg_generator.models import TraceOptions
from test_flat_color_api import request


def encoded(image):
    out=io.BytesIO();image.save(out,format='PNG');return out.getvalue()


class PipelineTests(unittest.TestCase):
    def test_magenta_fill_uses_original_geometry_in_workers_and_http(self):
        sketch = Image.new('RGB',(50,40),'white'); ImageDraw.Draw(sketch).rectangle((4,4,44,34),outline='#ff00ff',width=2)
        original = encoded(sketch)
        p = analyze_flat_color(original,original,RegionOptions(),ReferenceOptions())
        result = render_flat_color(p,[RegionDecision(r.id,'#ff00ff','confirmed') for r in p.regions.regions],expected_proposal_hash=p.proposal_hash)
        baseline = _convert(original,55,None,'trace',False,.65,6,ink_mode='magenta')
        converted = _convert(result.composite_png,55,None,'trace',False,.65,6,ink_mode='magenta',ink_source=original)
        self.assertEqual(baseline['files']['trazos.svg'],converted['files']['trazos.svg'])
        color = np.array(Image.open(io.BytesIO(base64.b64decode(converted['files']['color.png']['data']))).convert('RGBA'))
        self.assertEqual(tuple(color[20,20]),(255,0,255,255))
        status, body = request('/api/convert',{'file':result.composite_png,'ink_source':original,'ink_mode':'magenta','threshold':'55','shadows':'false'})
        self.assertEqual(status,200,body)
        import json
        self.assertEqual(json.loads(body)['files']['trazos.svg'],baseline['files']['trazos.svg'])

    def test_derived_source_requires_same_canvas_and_alpha(self):
        sketch = Image.new('RGB',(20,20),'white'); ImageDraw.Draw(sketch).rectangle((2,2,17,17),outline='#ff00ff')
        for image in (Image.new('RGB',(21,20),'white'),Image.new('RGBA',(20,20),(255,255,255,0))):
            with self.assertRaises(ValueError):
                _processing_image(encoded(image),TraceOptions(ink_mode='magenta'),encoded(sketch))

    def test_applied_source_preserves_geometry_and_supports_mask_edits(self):
        sketch=Image.new('RGB',(100,80),'white');draw=ImageDraw.Draw(sketch)
        draw.rectangle((8,8,90,70),outline='#ff00ff',width=3);draw.line((30,45,65,45),fill='#ff00ff',width=3)
        reference=Image.new('RGB',(100,80),'white');ImageDraw.Draw(reference).rectangle((8,8,90,70),outline='black',fill='#e8b888',width=3)
        original=encoded(sketch);p=analyze_flat_color(original,encoded(reference),RegionOptions(),ReferenceOptions())
        result=render_flat_color(p,[RegionDecision(r.id,'#e8b888','confirmed') for r in p.regions.regions],expected_proposal_hash=p.proposal_hash)
        baseline=_convert(original,55,None,'trace',False,.65,6,ink_mode='magenta',ink_source=original)
        converted=_convert(result.composite_png,55,None,'trace',False,.65,6,ink_mode='magenta',ink_source=original)
        self.assertEqual(baseline['files']['trazos.svg'],converted['files']['trazos.svg'])
        edits=[{'mode':'remove','size':8,'points':[[29,45],[66,45]]}]
        preview=_preview_mask(result.composite_png,55,'magenta','none',False,'trace',edits,ink_source=original)
        image=np.array(Image.open(io.BytesIO(base64.b64decode(preview['mask_preview_png']))))
        self.assertEqual(image[45,45],255)
        converted=_convert(result.composite_png,55,None,'trace',False,.65,6,ink_mode='magenta',mask_edits=edits,ink_source=original)
        self.assertGreater(converted['paths'],0)
        color=Image.open(io.BytesIO(base64.b64decode(converted['files']['color.png']['data']))).convert('RGBA')
        self.assertEqual(color.getpixel((45,45)),(232,184,136,255))
        self.assertEqual(encoded(sketch),original)
