"""Preset mapping and a real-engine regression for the Studio defaults."""
import base64
from pathlib import Path
import shutil
import subprocess
import unittest

from studio.app import _convert
from svg_generator import TraceOptions, convert_image


class StrokePresetTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'), 'Node.js no está disponible')
    def test_javascript_preset_configuration(self):
        root = Path(__file__).resolve().parent.parent
        result = subprocess.run(['node', '--test', str(root / 'tests/stroke_presets.test.cjs')],
                                cwd=root, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which('node'), 'Node.js no está disponible')
    def test_javascript_sidebar_preferences(self):
        root = Path(__file__).resolve().parent.parent
        result = subprocess.run(['node', '--test', str(root / 'tests/workspace_layout.test.cjs')],
                                cwd=root, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_cartoon_fixture_matches_the_existing_manual_engine_options(self):
        image = (Path(__file__).parent / 'fixtures' / 'pupils-small.png').read_bytes()
        studio = _convert(image, 90, None, 'trace', False, .65, 6,
                          simplify=3, ink_mode='neutral', suppress_dark_texture=False)
        manual = convert_image(image, TraceOptions(threshold=90, stroke_color='#000000',
                               simplify_tolerance=3, ink_mode='neutral'))
        self.assertEqual(base64.b64decode(studio['files']['trazos.svg']['data']).decode('utf-8'), manual.svg)


if __name__ == '__main__':
    unittest.main()
