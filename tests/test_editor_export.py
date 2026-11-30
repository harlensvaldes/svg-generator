import base64
import io
import unittest
import zipfile
from xml.etree import ElementTree

from studio.app import _convert, _replace_archive_strokes
from tests.test_mask_edits import source_image


class EditorExportTests(unittest.TestCase):
    def test_edited_archive_keeps_color_and_uses_manual_order_and_direction(self):
        generated = _convert(source_image(), 90, None, 'trace', False, .65, 6)
        original = base64.b64decode(generated['zip'])
        edited = b'<svg xmlns="http://www.w3.org/2000/svg" width="80px" height="60px" viewBox="0 0 80 60"><path id="second" d="M 65 45 L 10 45" fill="none" stroke="#000000" stroke-width="3"/><path id="first" d="M 10 20 L 65 20" fill="none" stroke="#000000" stroke-width="3"/></svg>'
        result = _replace_archive_strokes(original, edited)
        with zipfile.ZipFile(io.BytesIO(original)) as before, zipfile.ZipFile(io.BytesIO(result)) as after:
            names = before.namelist()
            stroke = next(n for n in names if n.endswith('-trazos.svg'))
            self.assertEqual(after.read(stroke), edited)
            for name in names:
                if name != stroke:
                    self.assertEqual(after.read(name), before.read(name))
            root = ElementTree.fromstring(after.read(stroke))
            self.assertEqual([p.get('id') for p in root], ['second', 'first'])
            self.assertEqual(root[0].get('d'), 'M 65 45 L 10 45')

    def test_mismatched_canvas_and_executable_svg_are_rejected(self):
        generated = _convert(source_image(), 90, None, 'trace', False, .65, 6)
        archive = base64.b64decode(generated['zip'])
        for svg in [
            b'<svg xmlns="http://www.w3.org/2000/svg" width="1px" height="1px" viewBox="0 0 1 1"/>',
            b'<svg xmlns="http://www.w3.org/2000/svg" width="80px" height="60px" viewBox="0 0 80 60"><script>alert(1)</script></svg>',
        ]:
            with self.subTest(svg=svg), self.assertRaises(ValueError):
                _replace_archive_strokes(archive, svg)
