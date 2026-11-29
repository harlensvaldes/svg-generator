"""Edited exports preserve the original layers and full-canvas geometry."""
import asyncio
import base64
import io
import unittest
import warnings
import zipfile

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageDraw

from studio.app import _color_group_variants, _convert, _export_edited, export_edited


def make_archive(files):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files:
            archive.writestr(name, data)
    return output.getvalue()


class ExportEditedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        image = Image.new("RGB", (48, 32), "white")
        ImageDraw.Draw(image).rectangle((12, 5, 35, 25), fill="#e08040", outline="black", width=2)
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        source = buffer.getvalue()
        result = _convert(source, 90, None, "trace", True, .65, 6, filename="dibujo.png")
        cls.original = base64.b64decode(result["zip"])
        cls.color_svg = base64.b64decode(_color_group_variants(source, inset=2, simplified_only=True)["simplified"])
        color = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(color).rectangle((15, 8, 32, 22), fill="#00aa77")
        buffer = io.BytesIO()
        color.save(buffer, format="PNG")
        cls.color_png = buffer.getvalue()

    def test_endpoint_preserves_original_strokes_and_shadows(self):
        async def request():
            return await export_edited(*[UploadFile(filename=name, file=io.BytesIO(data)) for name, data in (
                ("capas.zip", self.original), ("color.svg", self.color_svg), ("color.png", self.color_png))])
        response = asyncio.run(request())
        self.assertEqual(response.media_type, "application/zip")
        with zipfile.ZipFile(io.BytesIO(self.original)) as original, zipfile.ZipFile(io.BytesIO(response.body)) as edited:
            self.assertEqual(set(edited.namelist()), {"dibujo/dibujo-trazos.svg", "dibujo/dibujo-sombras.png",
                "dibujo/dibujo-color-simplificado.svg", "dibujo/dibujo-color-simplificado.png"})
            for name in ("dibujo/dibujo-trazos.svg", "dibujo/dibujo-sombras.png"):
                self.assertEqual(edited.read(name), original.read(name))
            self.assertEqual(edited.read("dibujo/dibujo-color-simplificado.svg"), self.color_svg)
            self.assertEqual(edited.read("dibujo/dibujo-color-simplificado.png"), self.color_png)
        with zipfile.ZipFile(io.BytesIO(self.original)) as original:
            self.assertIn("dibujo/dibujo-color.png", original.namelist())
            self.assertNotIn("dibujo/dibujo-color-simplificado.png", original.namelist())

    def test_legacy_archive_and_missing_shadows(self):
        with zipfile.ZipFile(io.BytesIO(self.original)) as original:
            stroke = original.read("dibujo/dibujo-trazos.svg")
        legacy = make_archive([("trazos.svg", stroke)])
        with zipfile.ZipFile(io.BytesIO(_export_edited(legacy, self.color_svg, self.color_png))) as result:
            self.assertEqual(set(result.namelist()), {"trazos.svg", "color-simplificado.svg", "color-simplificado.png"})
            self.assertEqual(result.read("trazos.svg"), stroke)

    def test_rejects_invalid_color_geometry_and_content(self):
        wrong_view = self.color_svg.replace(b"viewBox=\"0 0 48 32\"", b"viewBox=\"0 0 48 31\"")
        self.assertNotEqual(wrong_view, self.color_svg)
        for svg in (wrong_view, self.color_svg.replace(b"<svg ", b"<!DOCTYPE svg [<!ENTITY x 'oops'>]><svg ", 1),
                    self.color_svg.replace(b"</svg>", b"<script>evil()</script></svg>"),
                    self.color_svg.decode("utf-8").encode("utf-16")):
            with self.subTest(svg=svg[:50]), self.assertRaises(ValueError):
                _export_edited(self.original, svg, self.color_png)
        other = io.BytesIO()
        Image.new("RGBA", (47, 32)).save(other, format="PNG")
        for png in (other.getvalue(), b"not a PNG"):
            with self.subTest(png=png[:10]), self.assertRaises(ValueError):
                _export_edited(self.original, self.color_svg, png)

    def test_rejects_ambiguous_and_unsafe_archive_names(self):
        with zipfile.ZipFile(io.BytesIO(self.original)) as original:
            stroke = original.read("dibujo/dibujo-trazos.svg")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            duplicate = make_archive([("trazos.svg", stroke), ("trazos.svg", stroke)])
        for archive in (duplicate, make_archive([("trazos.svg", stroke), ("../evil", b"bad")]),
                        make_archive([("dibujo/dibujo-trazos.svg", stroke), ("otro/otro-trazos.svg", stroke)]),
                        make_archive([("trazos.svg", stroke.replace(b"</svg>", b"<script>evil()</script></svg>"))])):
            with self.assertRaises(ValueError):
                _export_edited(archive, self.color_svg, self.color_png)

    def test_endpoint_rejects_invalid_input(self):
        async def request():
            return await export_edited(*[UploadFile(filename=name, file=io.BytesIO(data)) for name, data in (
                ("capas.zip", self.original), ("color.svg", self.color_svg), ("color.png", b"bad"))])
        with self.assertRaises(HTTPException) as error:
            asyncio.run(request())
        self.assertEqual(error.exception.status_code, 422)


if __name__ == "__main__":
    unittest.main()
