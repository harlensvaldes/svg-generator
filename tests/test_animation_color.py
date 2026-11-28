"""Comprobación de la aparición de color durante la animación del Studio."""
from pathlib import Path
import shutil
import subprocess
import unittest


class AnimationColorTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'), 'Node.js no está disponible')
    def test_color_reveal_lifecycle(self):
        root = Path(__file__).resolve().parent.parent
        result = subprocess.run(['node', '--test', str(root / 'tests/animation_color.test.cjs')],
                                cwd=root, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which('node'), 'Node.js no está disponible')
    def test_animation_zoom_and_hand_bounds(self):
        root = Path(__file__).resolve().parent.parent
        result = subprocess.run(['node', '--test', str(root / 'tests/animation_zoom.test.cjs')],
                                cwd=root, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
