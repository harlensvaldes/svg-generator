"""Zone proposals are geometric, deterministic and independent of sequence."""
import asyncio
import io
import json
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw
from fastapi import UploadFile, HTTPException
from scipy import ndimage


def scene(connected=False, details=False):
    foreground = np.zeros((100, 160), bool)
    foreground[20:80, 15:65] = True
    foreground[20:80, 95:145] = True
    if connected:
        foreground[46:54, 65:95] = True
    ink = foreground & ~ndimage.binary_erosion(foreground, iterations=2)
    if details:
        for y in range(30, 70, 8):
            for x in range(25, 55, 8):
                ink[y:y+3, x:x+3] = True
    rgb = np.full((100, 160, 3), 255, np.uint8)
    return rgb, ink


def strokes():
    return [dict(id='left', points=[[20., y] for y in range(25, 76, 2)], width=3., length=50., closed=False),
            dict(id='right', points=[[130., y] for y in range(25, 76, 2)], width=3., length=50., closed=False)]


class GroupingTests(unittest.TestCase):
    def test_http_geometry_upload_exceeding_one_megabyte_is_supported(self):
        from studio.app import app
        rgb, ink = scene()
        source, mask = io.BytesIO(), io.BytesIO()
        Image.fromarray(np.where(ink[...,None],0,rgb).astype(np.uint8)).save(source,format='PNG')
        Image.fromarray(np.where(ink,0,255).astype(np.uint8)).save(mask,format='PNG')
        points = [[20.12345678901234, 25.+i%50] for i in range(140)]
        geometry = json.dumps([dict(id=f's{i}',points=points,width=3.,length=120.) for i in range(300)]).encode()
        self.assertGreater(len(geometry),1024*1024)
        boundary=b'grouping-http-test'
        body=b''
        for name,filename,data,kind in [('file','source.png',source.getvalue(),'image/png'),('mask','mask.png',mask.getvalue(),'image/png'),('strokes','strokes.json',geometry,'application/json')]:
            body+=b'--'+boundary+b'\r\n'+f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\nContent-Type: {kind}\r\n\r\n'.encode()+data+b'\r\n'
        body+=b'--'+boundary+b'--\r\n'
        async def request():
            messages=[]
            async def receive():
                return dict(type='http.request',body=body,more_body=False)
            async def send(message):
                messages.append(message)
            await app(dict(type='http',asgi={'version':'3.0'},http_version='1.1',method='POST',scheme='http',path='/api/stroke-zones',raw_path=b'/api/stroke-zones',root_path='',query_string=b'',headers=[(b'content-type',b'multipart/form-data; boundary='+boundary),(b'content-length',str(len(body)).encode())],client=('127.0.0.1',1),server=('127.0.0.1',8768)),receive,send)
            return messages
        messages=asyncio.run(request())
        self.assertEqual(messages[0]['status'],200,str(messages))
        result=json.loads(b''.join(m.get('body',b'') for m in messages[1:]))
        self.assertEqual(len(result['assignments']),300)

    def test_large_enclosed_parts_within_a_broad_body_get_separate_seeds(self):
        from svg_generator.grouping import analyze_zones
        image = Image.new('L', (160, 100), 255)
        draw = ImageDraw.Draw(image)
        draw.rectangle((10, 10, 150, 90), outline=0, width=2)
        draw.ellipse((22, 35, 50, 63), outline=0, width=2)
        draw.ellipse((110, 35, 138, 63), outline=0, width=2)
        ink = np.asarray(image) < 128
        items = [dict(id='left', points=[[35., 36.], [40., 36.]], width=2.),
                 dict(id='right', points=[[121., 36.], [126., 36.]], width=2.)]
        result = analyze_zones(np.full((100,160,3),255,np.uint8), ink, items)
        self.assertNotEqual(result['assignments']['left']['zone'], result['assignments']['right']['zone'])

    def test_primary_zone_uses_length_instead_of_number_of_vertices(self):
        from svg_generator.grouping import analyze_zones
        rgb, ink = scene()
        labels = np.ones(ink.shape, np.int32)
        labels[:, 65:] = 2
        item = dict(id='crossing', points=[[20.+i, 40.] for i in range(10)]+[[70., 40.], [140., 40.]], width=3.)
        with patch('svg_generator.grouping._partition', return_value=(labels, labels > 0, labels.astype(float))):
            result = analyze_zones(rgb, ink, [item])
        self.assertEqual(result['zones'][0]['bounds'][0], 65.)

    def test_zero_length_legacy_stroke_remains_assigned(self):
        from svg_generator.grouping import analyze_zones
        item = dict(id='dot', points=[[40., 40.], [40., 40.]], width=1., length=0.)
        self.assertEqual(set(analyze_zones(*scene(), [item])['assignments']), {'dot'})

    def test_touching_lobes_and_separate_objects_get_distinct_primary_zones(self):
        from svg_generator.grouping import analyze_zones
        for connected in (False, True):
            with self.subTest(connected=connected):
                result = analyze_zones(*scene(connected), strokes())
                self.assertNotEqual(result['assignments']['left']['zone'], result['assignments']['right']['zone'])
                self.assertEqual(set(result['assignments']), {'left', 'right'})
                self.assertLessEqual(len(result['zones']), 32)

    def test_input_order_does_not_change_results_or_mutate_input(self):
        from svg_generator.grouping import analyze_zones
        rgb, ink = scene(True)
        expected_ink = ink.copy()
        first = analyze_zones(rgb, ink, strokes())
        second = analyze_zones(rgb, ink, list(reversed(strokes())))
        self.assertEqual(first, second)
        np.testing.assert_array_equal(ink, expected_ink)

    def test_many_small_interior_marks_do_not_each_create_a_zone(self):
        from svg_generator.grouping import analyze_zones
        result = analyze_zones(*scene(True, True), strokes())
        self.assertLessEqual(len(result['zones']), 4)

    def test_micro_requires_short_and_thin_and_retains_every_stroke(self):
        from svg_generator.grouping import analyze_zones
        items = strokes() + [dict(id='tiny', points=[[40., 40.], [40.5, 40.]], width=.3, length=.5),
                             dict(id='joint', points=[[45., 40.], [45.5, 40.]], width=4., length=.5)]
        result = analyze_zones(*scene(True), items)
        self.assertEqual(result['assignments']['tiny']['pass'], 'micro')
        self.assertNotEqual(result['assignments']['joint']['pass'], 'micro')
        self.assertEqual(set(result['assignments']), {item['id'] for item in items})

    def test_invalid_samples_ids_or_dimensions_are_rejected(self):
        from svg_generator.grouping import analyze_zones
        rgb, ink = scene()
        invalid = [[{**strokes()[0], 'points': [[float('nan'), 1.]]}],
                   [{**strokes()[0], 'points': [[200., 1.]]}],
                   [strokes()[0], strokes()[0]],
                   [{**strokes()[0], 'width': -1}], []]
        for items in invalid:
            with self.subTest(items=items), self.assertRaises(ValueError):
                analyze_zones(rgb, ink, items)
        with self.assertRaises(ValueError):
            analyze_zones(rgb, ink[:50], strokes())

    def test_endpoint_decodes_and_validates_real_uploads(self):
        from studio.grouping import stroke_zones
        rgb, ink = scene()
        output = io.BytesIO()
        image = Image.fromarray(rgb)
        draw = ImageDraw.Draw(image)
        draw.rectangle((15, 20, 64, 79), outline='black', width=2)
        image.save(output, format='PNG')
        mask_output = io.BytesIO()
        Image.fromarray(np.where(ink, 0, 255).astype(np.uint8)).save(mask_output, format='PNG')
        result = asyncio.run(stroke_zones(UploadFile(file=io.BytesIO(output.getvalue()), filename='source.png'),
                                          UploadFile(file=io.BytesIO(mask_output.getvalue()), filename='mask.png'),
                                          UploadFile(file=io.BytesIO(json.dumps(strokes()).encode()),filename='strokes.json'), 'all'))
        self.assertEqual(set(result['assignments']), {'left', 'right'})
        with self.assertRaises(HTTPException):
            asyncio.run(stroke_zones(UploadFile(file=io.BytesIO(output.getvalue()), filename='source.png'),
                                     UploadFile(file=io.BytesIO(b'bad'), filename='mask.png'), UploadFile(file=io.BytesIO(b'[]'),filename='strokes.json'), 'all'))

    def test_applied_mask_does_not_require_source_ink_to_be_redetected(self):
        from studio.grouping import _analyze
        source, mask = io.BytesIO(), io.BytesIO()
        image = Image.new('RGB', (100,100), 'white')
        ImageDraw.Draw(image).line((10,50,90,50), fill=(248,248,248), width=4)
        image.save(source,format='PNG')
        applied = Image.new('L',(100,100),255)
        ImageDraw.Draw(applied).line((10,50,90,50),fill=0,width=4)
        applied.save(mask,format='PNG')
        result = _analyze(source.getvalue(),mask.getvalue(),json.dumps([dict(id='light',points=[[10.,50.],[90.,50.]],width=4.,length=80.)]),'all')
        self.assertEqual(set(result['assignments']), {'light'})
