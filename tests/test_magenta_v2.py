import io
import unittest
import numpy as np
from PIL import Image
from svg_generator.image import magenta_ink_mask, magenta_ink_mask_v2
from svg_generator.magenta_inspection import MagentaConfig, MagentaInspection
from svg_generator.models import TraceOptions
from studio.app import _preview_mask, _convert
import base64

class MagentaV2Tests(unittest.TestCase):
    def test_boundaries_and_independence(self):
        rgb=np.array([[[100,0,75],[100,0,74],[20,0,20],[19,0,19],[128,0,128],[255,0,0],[0,0,255],[128,128,128]]],dtype=np.float32)
        alpha=np.ones((1,8))
        self.assertEqual(magenta_ink_mask_v2(rgb,alpha).tolist(),[[True,False,True,False,True,False,False,False]])
        self.assertTrue(magenta_ink_mask_v2(rgb,alpha,amplitude=16)[0,1])
        self.assertFalse(magenta_ink_mask_v2(rgb,alpha,minimum=21)[0,2])
        self.assertFalse(magenta_ink_mask_v2(rgb,alpha,luminance=129)[0,4])
        alpha[0,0]=0
        self.assertFalse(magenta_ink_mask_v2(rgb,alpha)[0,0])
    def test_classic_equivalence(self):
        rng=np.random.default_rng(42); rgb=rng.integers(0,256,(150,200,3)).astype(np.float32); alpha=rng.random((150,200)); alpha[0]=0
        for s in (0,25,50,75,100):
            minimum=20+(50-s)*(.30 if s<=50 else .28); q=.30+(50-s)*.003
            np.testing.assert_array_equal(magenta_ink_mask(rgb,alpha,s),magenta_ink_mask_v2(rgb,alpha,60*(1-q),minimum))
    def test_preview_conversion_and_session(self):
        image=Image.new('RGBA',(24,24),'white')
        for y in range(4,20):
            for x in range(4,20): image.putpixel((x,y),(200,20,160,255))
        stream=io.BytesIO(); image.save(stream,format='PNG'); data=stream.getvalue()
        session=MagentaInspection(data,'fixture'); before=session.configuration(); cfg=MagentaConfig(detector='v2',amplitude=30)
        mask=session.simulate(cfg)['mask']; self.assertEqual(before,session.configuration())
        self.assertTrue(session.overlay_png(mask).startswith(b'\x89PNG')); self.assertEqual(session.compare(mask,mask)['only_first'],0)
        session.apply(cfg); self.assertEqual(session.configuration()['detector'],'v2'); session.restore(); self.assertEqual(session.configuration(),before)
        preview=_preview_mask(data,None,'magenta','none',False,'trace',magenta_detector='v2',magenta_amplitude=30)
        result=_convert(data,None,None,'trace',False,.65,6,ink_mode='magenta',magenta_detector='v2',magenta_amplitude=30)
        self.assertEqual(preview['mask_preview_png'],result['mask_preview_png'])
        self.assertEqual(result['color_group_options']['magenta_detector'],'v2')
    def test_zero_minimum_excludes_neutral_but_retains_weak_color(self):
        rgb=np.array([[[0,0,0],[255,255,255],[128,128,128],[129,128,129],
                       [128,128,129],[1,0,1],[255,254,255]]], dtype=np.float32)
        alpha=np.array([[1,1,1,1,1,1,0]], dtype=np.float32)
        self.assertEqual(magenta_ink_mask_v2(rgb,alpha,amplitude=60,minimum=0).tolist(),
                         [[False,False,False,True,True,True,False]])
        self.assertFalse(magenta_ink_mask_v2(rgb,alpha,amplitude=15,minimum=0)[0,4])

    def test_empty_mask_preview_programmatic_and_generation(self):
        image=Image.new('RGBA',(24,24),(128,128,128,255)); stream=io.BytesIO(); image.save(stream,format='PNG'); data=stream.getvalue()
        session=MagentaInspection(data,'neutral',MagentaConfig(detector='v2',minimum=0))
        config=session.configuration(); result=session.simulate(); mask=result['mask']
        self.assertFalse(mask.any()); self.assertEqual(session.configuration(),config)
        self.assertEqual(session.pixel(0,0)['rgba_source'],[128,128,128,255])
        self.assertEqual(session.inspect((0,0,2,2))['pixels'],4)
        self.assertEqual(sum(session.distribution(bins=8)['channels'][0]),576)
        self.assertTrue(session.mask_png(mask).startswith(b'\x89PNG'))
        self.assertTrue(session.overlay_png(mask).startswith(b'\x89PNG'))
        self.assertEqual(session.compare(mask,mask)['intersection'],0)
        for preprocessing in ('none','closing','components'):
            preview=_preview_mask(data,None,'magenta',preprocessing,False,'trace',magenta_detector='v2',magenta_minimum=0)
            self.assertEqual(preview['ink_pixels'],0)
            self.assertEqual(np.array(Image.open(io.BytesIO(base64.b64decode(preview['mask_preview_png'])))).min(),255)
        with self.assertRaisesRegex(ValueError,'No ink selected'):
            _convert(data,None,None,'trace',False,.65,6,ink_mode='magenta',magenta_detector='v2',magenta_minimum=0)

    def test_edits_may_remove_or_restore_all_ink(self):
        image=Image.new('RGB',(24,24),'white')
        image.putpixel((12,12),(255,0,255))
        stream=io.BytesIO(); image.save(stream,format='PNG'); data=stream.getvalue()
        remove=[{'mode':'remove','size':20,'points':[[12,12]]}]
        preview=_preview_mask(data,None,'magenta','none',False,'trace',remove,magenta_detector='v2')
        self.assertEqual(preview['ink_pixels'],0)
        with self.assertRaisesRegex(ValueError,'No ink selected'):
            _convert(data,None,None,'trace',False,.65,6,ink_mode='magenta',magenta_detector='v2',mask_edits=remove)
        empty=Image.new('RGB',(24,24),'white'); stream=io.BytesIO(); empty.save(stream,format='PNG')
        add=[{'mode':'add','size':5,'points':[[12,12]]}]
        preview=_preview_mask(stream.getvalue(),None,'magenta','none',False,'trace',add,magenta_detector='v2')
        self.assertGreater(preview['ink_pixels'],0)

    def test_validation(self):
        for kwargs in ({'magenta_amplitude':61},{'magenta_minimum':-1},{'magenta_luminance':float('nan')},{'magenta_detector':'bad'}):
            with self.assertRaises(ValueError): TraceOptions(**kwargs)

if __name__=='__main__': unittest.main()
