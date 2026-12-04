"""Erased ink must reveal neighboring color in every Studio color output."""
import asyncio
import base64
import io
import json
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
from fastapi import UploadFile
from PIL import Image, ImageDraw

from studio.app import _convert, _color_group_variants, color_groups
from svg_generator import TraceOptions
from svg_generator.color_regions import _color_selection, color_png
from svg_generator.image import prepare_image


SKIN = (255, 192, 128)
ERASE = [{'mode': 'remove', 'size': 11, 'points': [[27, 45], [73, 45]]}]


def face_image(ink='black'):
    image = Image.new('RGB', (120, 100), 'white')
    draw = ImageDraw.Draw(image)
    draw.rectangle((12, 10, 108, 90), fill=SKIN, outline=ink, width=3)
    if ink == 'black':
        draw.line((30, 45, 70, 45), fill='#aaaaaa', width=5)
    draw.line((30, 45, 70, 45), fill=ink, width=3)
    draw.line((35, 26, 65, 26), fill=ink, width=3)
    draw.rectangle((78, 58, 92, 72), fill='white')
    output = io.BytesIO()
    image.save(output, format='PNG')
    return output.getvalue()


def png_pixels(encoded):
    return np.array(Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGBA'))


class MaskColorTests(unittest.TestCase):
    def selection(self, data=None, ink_mode='all', edits=None):
        from svg_generator.mask_color import edited_color_selection
        prepared = prepare_image(data or face_image(), TraceOptions(threshold=90, ink_mode=ink_mode))
        original = _color_selection(prepared, 'auto')
        copies = [item.copy() if isinstance(item, np.ndarray) else item for item in original]
        selection = edited_color_selection(prepared, ERASE if edits is None else edits, selection=original)
        for before, after in zip(copies, original):
            if isinstance(before, np.ndarray):
                self.assertTrue(np.array_equal(before, after), 'source selection mutated')
        png, _ = color_png(prepared, _selection=selection, fill_under_ink=False)
        return np.array(Image.open(io.BytesIO(png)).convert('RGBA')), selection

    def test_erased_mouth_and_gray_fringe_recover_flat_skin_only(self):
        pixels, _ = self.selection()
        self.assertEqual(tuple(pixels[45, 50]), (*SKIN, 255))
        self.assertEqual(tuple(pixels[43, 50]), (*SKIN, 255))
        self.assertEqual(tuple(pixels[35, 50]), (*SKIN, 255))
        self.assertEqual(pixels[26, 50, 3], 0, 'remaining ink must stay omitted')
        self.assertEqual(pixels[10, 50, 3], 0, 'outline must stay omitted')
        self.assertEqual(pixels[0, 0, 3], 0, 'background must stay transparent')
        self.assertEqual(tuple(pixels[65, 85]), (255, 255, 255, 255))

    def test_magenta_erased_ink_uses_surrounding_color(self):
        pixels, _ = self.selection(face_image('#ff00ff'), 'magenta')
        self.assertEqual(tuple(pixels[45, 50]), (*SKIN, 255))
        self.assertEqual(pixels[26, 50, 3], 0)

    def test_erased_black_ink_cleans_its_chromatic_antialiased_rim(self):
        image = Image.open(io.BytesIO(face_image())).convert('RGB')
        draw = ImageDraw.Draw(image)
        # A black line blended into orange has colored edge pixels. Their
        # RGB spread exceeds the neutral-ink detector's 35-point threshold.
        draw.line((30, 45, 70, 45), fill=(115, 86, 58), width=7)
        draw.line((30, 45, 70, 45), fill='black', width=3)
        stream = io.BytesIO()
        image.save(stream, format='PNG')
        pixels, _ = self.selection(stream.getvalue(), ink_mode='neutral')
        for y in range(42, 49):
            self.assertEqual(tuple(pixels[y, 50]), (*SKIN, 255), f'ghost ink at row {y}')

    def test_fringe_cleanup_preserves_intentional_white_next_to_erased_ink(self):
        image = Image.open(io.BytesIO(face_image())).convert('RGB')
        ImageDraw.Draw(image).rectangle((48, 42, 52, 43), fill='white')
        stream = io.BytesIO()
        image.save(stream, format='PNG')
        pixels, _ = self.selection(stream.getvalue())
        self.assertEqual(tuple(pixels[43, 50]), (255, 255, 255, 255))

    def test_fringe_cleanup_follows_erased_ink_beyond_the_binary_brush_edge(self):
        image = Image.open(io.BytesIO(face_image())).convert('RGB')
        draw = ImageDraw.Draw(image)
        draw.line((30, 45, 70, 45), fill=(115, 86, 58), width=7)
        draw.line((30, 45, 70, 45), fill='black', width=3)
        stream = io.BytesIO()
        image.save(stream, format='PNG')
        edits = [{'mode': 'remove', 'size': 3, 'points': [[30.5, 45.5], [70.5, 45.5]]}]
        pixels, _ = self.selection(stream.getvalue(), ink_mode='neutral', edits=edits)
        self.assertEqual(tuple(pixels[42, 50]), (*SKIN, 255), 'fringe lies outside the binary brush')
        partial = [{'mode': 'remove', 'size': 3, 'points': [[45.5, 45.5], [55.5, 45.5]]}]
        pixels, _ = self.selection(stream.getvalue(), ink_mode='neutral', edits=partial)
        self.assertEqual(tuple(pixels[43, 42]), (115, 86, 58, 255), 'remaining stroke edge must stay unchanged')

    def test_caesar_erased_mouth_has_no_dark_color_contour_on_empty_mask(self):
        from svg_generator.mask_edits import apply_mask_edits
        source = Path(__file__).resolve().parents[1] / 'examples/referencias/julio-cesar/julio-cesar.png'
        edits = [{'mode': 'remove', 'size': 30, 'points': [[400, 233], [419, 241], [445, 243], [473, 239], [492, 231]]}]
        prepared = prepare_image(source.read_bytes(), TraceOptions(threshold=90, ink_mode='neutral'))
        mask = apply_mask_edits(prepared.mask, edits)
        region = np.s_[234:249, 415:481]
        self.assertFalse(mask[region].any(), 'the mouth really was removed from tracing')
        pixels, _ = self.selection(source.read_bytes(), ink_mode='neutral', edits=edits)
        self.assertTrue(np.all(pixels[region][..., 0] >= 220), 'dark antialiased outline remains in color')
        self.assertTrue(np.all(pixels[region][..., 3] == 255))

    def test_added_only_and_no_edits_leave_color_unchanged(self):
        prepared = prepare_image(face_image(), TraceOptions())
        expected, _ = color_png(prepared, fill_under_ink=False)
        for edits in ([], [{'mode': 'add', 'size': 7, 'points': [[40, 35], [60, 35]]}]):
            pixels, _ = self.selection(edits=edits)
            self.assertTrue(np.array_equal(pixels, np.array(Image.open(io.BytesIO(expected)))))

    def test_add_after_remove_restores_ink_exclusion(self):
        pixels, _ = self.selection(edits=ERASE + [{'mode': 'add', 'size': 11, 'points': [[45, 45], [55, 45]]}])
        self.assertEqual(pixels[45, 50, 3], 0)
        self.assertEqual(tuple(pixels[45, 35]), (*SKIN, 255))

    def test_eraser_crossing_outline_preserves_exterior_and_white_region(self):
        pixels, _ = self.selection(edits=[{'mode': 'remove', 'size': 23, 'points': [[3, 45], [100, 65]]}])
        self.assertEqual(pixels[45, 0, 3], 0)
        self.assertEqual(tuple(pixels[65, 85]), (255, 255, 255, 255))

    def test_no_neighbor_samples_keeps_missing_color_transparent(self):
        from svg_generator.mask_color import edited_color_selection
        prepared = prepare_image(face_image(), TraceOptions())
        ink = np.ones((100, 120), bool)
        selection = (ink.copy(), ink.copy(), {}, np.zeros_like(ink), None)
        result = edited_color_selection(prepared, ERASE, selection=selection)
        self.assertTrue(result[1][45, 50])

    def test_unrelated_large_eraser_does_not_change_an_earlier_color_repair(self):
        image = Image.new('RGB', (200, 160), 'white')
        draw = ImageDraw.Draw(image)
        draw.rectangle((60, 40, 180, 140), fill=SKIN, outline='black', width=3)
        draw.rectangle((100, 45, 130, 130), fill='black')
        stream = io.BytesIO()
        image.save(stream, format='PNG')
        edits = [{'mode': 'remove', 'size': 1, 'points': [[115.5, 80.5]]}]
        before, _ = self.selection(stream.getvalue(), edits=edits)
        after, _ = self.selection(stream.getvalue(), edits=edits + [{'mode': 'remove', 'size': 32, 'points': [[10, 10]]}])
        self.assertTrue(np.array_equal(before, after), 'an eraser on empty background changed an earlier repair')

    def test_generation_and_palette_share_applied_edits(self):
        from test_magenta_color_layers import color_at
        from svg_generator.mask_color import edited_color_selection
        from svg_generator.color_regions import color_layer
        data = face_image()
        result = _convert(data, 90, None, 'trace', False, .65, 6, color_format='both', mask_edits=ERASE, color_fill_under_ink=False)
        pixels = png_pixels(result['files']['color.png']['data'])
        self.assertEqual(tuple(pixels[45, 50]), (*SKIN, 255))
        self.assertEqual(result['color_group_options']['mask_edits'], ERASE)
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(result['zip']))) as archive:
            png_name = next(name for name in archive.namelist() if name.endswith('-color.png'))
            zipped = Image.open(io.BytesIO(archive.read(png_name))).convert('RGBA')
            self.assertEqual(zipped.getpixel((50, 45)), (*SKIN, 255))
        prepared = prepare_image(data, TraceOptions())
        selection = edited_color_selection(prepared, ERASE)
        svg, _ = color_layer(prepared, _selection=selection, fill_under_ink=False)
        self.assertEqual(base64.b64decode(result['files']['color.svg']['data']).decode(), svg)
        self.assertEqual(color_at(svg, 50, 45), '#ffc080')
        groups = _color_group_variants(data, inset=0, mask_edits=result['color_group_options']['mask_edits'], fill_under_ink=False)
        self.assertEqual(base64.b64decode(groups['actual']).decode(), svg)
        self.assertEqual(color_at(base64.b64decode(groups['simplified']).decode(), 50, 45), '#ffc080')
        self.assertTrue(ElementTree.fromstring(base64.b64decode(groups['simplified'])).findall('{*}path'))

    def test_palette_endpoint_accepts_edits_and_old_requests(self):
        data = face_image()
        async def request(edits):
            return await color_groups(UploadFile(filename='face.png', file=io.BytesIO(data)),
                                      False, False, 0, False, 'all', json.dumps(edits))
        edited = asyncio.run(request(ERASE))
        original = asyncio.run(request([]))
        self.assertNotEqual(edited['actual'], original['actual'])
