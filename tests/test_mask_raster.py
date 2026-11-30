"""The Python renderer shares hand-checked pixel fixtures with the browser."""
import json
from pathlib import Path
import unittest

import numpy as np
from svg_generator.mask_edits import apply_mask_edits


class MaskRasterTests(unittest.TestCase):
    def test_shared_brush_geometry(self):
        fixtures = json.loads((Path(__file__).parent / 'fixtures/mask-brush.json').read_text())
        for fixture in fixtures:
            with self.subTest(fixture['name']):
                base = np.zeros((fixture['height'], fixture['width']), bool)
                result = apply_mask_edits(base, fixture['edits'])
                actual = [''.join(str(int(x)) for x in row) for row in result]
                self.assertEqual(actual, fixture['rows'])
                self.assertFalse(base.any())
