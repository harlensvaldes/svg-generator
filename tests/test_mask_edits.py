"""Manual ink corrections must affect tracing, never the original artwork."""
import base64
import io
import unittest

import numpy as np
from PIL import Image, ImageDraw

from svg_generator.mask_edits import apply_mask_edits
from studio.app import _convert, _preview_mask


def source_image():
    image = Image.new('RGB', (80, 60), 'white')
    draw = ImageDraw.Draw(image)
    draw.line((10, 20, 30, 20), fill='black', width=3)
    draw.line((40, 20, 65, 20), fill='black', width=3)
    draw.line((10, 45, 65, 45), fill='black', width=3)
    stream = io.BytesIO()
    image.save(stream, format='PNG')
    return stream.getvalue()


class MaskEditTests(unittest.TestCase):
    def test_add_and_remove_use_image_coordinates_and_leave_input_unchanged(self):
        mask = np.zeros((20, 30), dtype=bool)
        mask[10, :] = True
        edited = apply_mask_edits(mask, [
            {'mode': 'add', 'size': 3, 'points': [[5, 2], [5, 18]]},
            {'mode': 'remove', 'size': 5, 'points': [[15, 10]]},
        ])
        self.assertTrue(edited[5, 5])
        self.assertFalse(edited[10, 15])
        self.assertTrue(mask[10, 15])
        self.assertFalse(mask[5, 5])

    def test_manual_bridge_appears_in_preview_and_generated_svg_without_changing_color(self):
        data = source_image()
        edits = [{'mode': 'add', 'size': 3, 'points': [[28, 20], [42, 20]]}]
        original = _convert(data, 90, None, 'trace', False, .65, 6)
        result = _convert(data, 90, None, 'trace', False, .65, 6, mask_edits=edits)
        preview = _preview_mask(data, 90, 'all', 'none', False, 'trace', mask_edits=edits)
        a = np.array(Image.open(io.BytesIO(base64.b64decode(result['mask_preview_png']))))
        b = np.array(Image.open(io.BytesIO(base64.b64decode(preview['mask_preview_png']))))
        self.assertTrue(np.array_equal(a, b))
        self.assertEqual(int(a[20, 35]), 0)
        self.assertLess(result['paths'], original['paths'])
        self.assertEqual(result['files']['color.png'], original['files']['color.png'])

    def test_remove_gesture_removes_the_entire_unwanted_line(self):
        edits = [{'mode': 'remove', 'size': 7, 'points': [[5, 45], [70, 45]]}]
        result = _convert(source_image(), 90, None, 'trace', False, .65, 6, mask_edits=edits)
        mask = np.array(Image.open(io.BytesIO(base64.b64decode(result['mask_preview_png']))))
        self.assertTrue(np.all(mask[45, :] == 255))
        self.assertEqual(result['paths'], 2)

    def test_invalid_or_excessive_brush_data_is_rejected(self):
        mask = np.zeros((20, 30), dtype=bool)
        for edit in [
            {'mode': 'paint', 'size': 3, 'points': [[1, 1]]},
            {'mode': 'add', 'size': 0, 'points': [[1, 1]]},
            {'mode': 'add', 'size': 3, 'points': [[float('nan'), 1]]},
            {'mode': 'add', 'size': 3, 'points': [[31, 1]]},
            {'mode': 'add', 'size': 3, 'points': []},
        ]:
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                apply_mask_edits(mask, [edit])
