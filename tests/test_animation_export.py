import io
import shutil
import subprocess
import unittest
from pathlib import Path

from PIL import Image
from studio.animation import encode_gif


def png(size, color):
    output = io.BytesIO()
    Image.new('RGB', size, color).save(output, format='PNG')
    return output.getvalue()


class AnimationExportTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'), 'Node.js no está disponible')
    def test_frontend_gif_frames_and_color(self):
        root = Path(__file__).resolve().parent.parent
        result = subprocess.run(['node', '--test', str(root / 'tests/animation_export_frontend.test.cjs')],
                                cwd=root, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_gif_has_ordered_frames_and_expected_timing(self):
        result = encode_gif([png((16, 12), 'white'), png((16, 12), 'black')], 10)
        with Image.open(io.BytesIO(result)) as gif:
            self.assertEqual(gif.format, 'GIF')
            self.assertEqual(gif.size, (16, 12))
            self.assertEqual(gif.n_frames, 2)
            self.assertEqual(gif.info['duration'], 100)
            self.assertEqual(gif.convert('RGB').getpixel((5, 5)), (255, 255, 255))
            gif.seek(1)
            self.assertEqual(gif.convert('RGB').getpixel((5, 5)), (0, 0, 0))

    def test_rejects_invalid_frame_count_format_size_and_fps(self):
        good = png((10, 10), 'white')
        for frames, fps in [([good], 10), ([good, good], 0),
                            ([good, b'bad'], 10),
                            ([good, png((11, 10), 'black')], 10),
                            ([png((641, 1), 'white')] * 2, 10)]:
            with self.subTest(fps=fps, count=len(frames)), self.assertRaises(ValueError):
                encode_gif(frames, fps)

    def test_twenty_seconds_are_encoded_at_ten_frames_per_second(self):
        light, dark = png((4, 4), 'white'), png((4, 4), 'black')
        result = encode_gif([light, dark] * 100, 10)
        with Image.open(io.BytesIO(result)) as gif:
            self.assertEqual(gif.n_frames, 200)
            self.assertEqual(sum(self._frame_duration(gif, i) for i in range(gif.n_frames)), 20_000)

    @staticmethod
    def _frame_duration(gif, index):
        gif.seek(index)
        return gif.info['duration']

    def test_gif_service_reports_availability(self):
        from studio.app import animation_gif_status
        self.assertEqual(animation_gif_status(), {'available': True})


if __name__ == '__main__':
    unittest.main()
