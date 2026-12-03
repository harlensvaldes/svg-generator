import hashlib
from pathlib import Path
import tempfile
import unittest
from PIL import Image
import sys
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from canvas_adapter import adapt as adapt_limited

def adapt(source, destination, p, q):
    return adapt_limited(source, destination, p, q, max_pixels=1000000)


class CanvasAdapterTests(unittest.TestCase):
    def test_pixel_budget_enforced_before_output_allocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/'src.png'; dst=Path(tmp)/'out.png'
            Image.new('RGB',(7,4),'magenta').save(src)
            before=src.read_bytes()
            with patch('canvas_adapter.Image.new', side_effect=AssertionError('output allocated')):
                with self.assertRaisesRegex(ValueError, 'exceeds max_pixels'):
                    adapt_limited(src,dst,4,3,max_pixels=47)
            self.assertFalse(dst.exists()); self.assertEqual(src.read_bytes(),before)
            report=adapt_limited(src,dst,4,3,max_pixels=48)
            self.assertEqual(report['output_size'],[8,6]); self.assertEqual(report['max_pixels'],48)
            with self.assertRaises(ValueError):
                adapt_limited(src,Path(tmp)/'bad.png',1,1,max_pixels=0)
    def test_exact_ratio_pixel_preservation_and_odd_padding(self):
        cases = [((7, 4), (4, 3), (8, 6), (0, 1, 1, 1)),
                 ((4, 7), (3, 4), (6, 8), (1, 0, 1, 1)),
                 ((5, 3), (1, 1), (5, 5), (0, 1, 0, 1)),
                 ((4, 4), (2, 2), (4, 4), (0, 0, 0, 0))]
        with tempfile.TemporaryDirectory() as tmp:
            for idx, (size, ratio, expected, padding) in enumerate(cases):
                with self.subTest(size=size, ratio=ratio):
                    src=Path(tmp)/f'{idx}.png'; dst=Path(tmp)/f'{idx}-out.png'
                    mode='RGBA' if idx == 1 else 'RGB'
                    color=(70, 20, 200, 255) if mode=='RGBA' else (70,20,200)
                    Image.new(mode, size, color).save(src)
                    before=src.read_bytes(); report=adapt(src,dst,*ratio)
                    self.assertEqual(before,src.read_bytes())
                    self.assertEqual(tuple(report['output_size']),expected)
                    self.assertEqual(tuple(report['padding_ltrb']),padding)
                    self.assertTrue(report['exact_ratio_verified'] and report['pixels_verified'] and report['padding_verified'])
                    with Image.open(dst) as out, Image.open(src) as orig:
                        x,y=report['offset_xy']
                        self.assertEqual(out.crop((x,y,x+size[0],y+size[1])).tobytes(),orig.tobytes())
                        self.assertEqual(out.mode,mode)

    def test_no_overwrite_or_invalid_ratios(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/'src.png'; dst=Path(tmp)/'dest.png'; Image.new('RGB',(3,2),'magenta').save(src)
            original=src.read_bytes(); dst.write_bytes(b'protected')
            with self.assertRaises(FileExistsError): adapt(src,dst,1,1)
            with self.assertRaises(FileExistsError): adapt(src,src,1,1)
            with self.assertRaises(ValueError): adapt(src,Path(tmp)/'new.png',0,1)
            self.assertEqual(dst.read_bytes(),b'protected'); self.assertEqual(src.read_bytes(),original)

    def test_rejects_transparency_and_unsupported_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/'src.png'; dst=Path(tmp)/'new.png'
            Image.new('RGBA',(3,2),(255,0,255,128)).save(src)
            with self.assertRaises(ValueError): adapt(src,dst,1,1)
            Image.new('L',(3,2),128).save(src)
            with self.assertRaises(ValueError): adapt(src,dst,1,1)
            Image.new('RGB',(3,2),'white').save(src,icc_profile=b'profile')
            with self.assertRaises(ValueError): adapt(src,dst,1,1)
            self.assertFalse(dst.exists())

    def test_independent_derivatives_are_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/'src.png'; a=Path(tmp)/'a.png'; b=Path(tmp)/'b.png'
            Image.new('RGB',(9,16),(220,4,220)).save(src)
            one=adapt(src,a,9,16); two=adapt(src,b,18,32)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            self.assertEqual(one['destination_sha256'],two['destination_sha256'])


if __name__ == '__main__': unittest.main()
